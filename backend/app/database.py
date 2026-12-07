import logging
import sqlite3
import struct
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import mssql_python
from azure.core.credentials import AccessToken, TokenCredential
from azure.identity import AzureCliCredential, ManagedIdentityCredential
from mssql_python.constants import ConstantsDDBC
from mssql_python.retry import DEFAULT_RETRIABLE_SQLSTATES

from app.config import Settings

logger = logging.getLogger(__name__)

# The two tables live in one of two databases, chosen by the settings: the
# SQLite file, or a SQL Server such as Azure SQL Database. Every function
# that reads or writes a table takes either kind of connection.
DatabaseConnection = sqlite3.Connection | mssql_python.Connection

# The base classes of the errors of the two drivers, for code that handles
# a failed statement the same way on both databases.
DATABASE_ERRORS = (sqlite3.Error, mssql_python.Error)

# The SQLite tables. On SQL Server the tables are made by the script named
# below, not by the application.
# conversations.id is text, not a number, because it is the same value as the
# session id that the agent module makes.
# conversations.title stays empty until the first message of the
# conversation, which sets it.
# Every time is in UTC. The two times of a conversation also keep
# milliseconds, because the list of conversations is ordered by
# last_active_at, and whole seconds would often be equal.
# conversations.last_active_at is the time of the last activity. A new
# conversation has the same value in both of its times, because SQLite gives
# 'now' one value for the whole of one statement.
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE TABLE IF NOT EXISTS conversations (
    id             TEXT PRIMARY KEY,
    user_id        INTEGER NOT NULL REFERENCES users(id),
    title          TEXT,
    created_at     TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    last_active_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);
"""

# The path of the T-SQL script, from the repository root. Only named in
# messages: the application never runs it.
SQL_SERVER_TABLES_SCRIPT = "backend/sql/azure_sql_tables.sql"

# A token is asked for again this long before it expires, so that it cannot
# expire while a connection signs in with it.
TOKEN_RENEW_SECONDS = 5 * 60

# The pause between two tries to connect to a database that is waking up.
PAUSE_BETWEEN_TRIES_SECONDS = 5.0

# Error numbers of Azure SQL Database that mean "not available yet, try
# again": 40613, the database is not available, which a paused database
# answers while it wakes; 40197 and 40501, the service is busy or moving the
# database; 49918 to 49920, not enough resources at this moment.
WAKING_ERROR_NUMBERS = frozenset({40613, 40197, 40501, 49918, 49919, 49920})


class MissingTablesError(RuntimeError):
    pass


@dataclass(frozen=True)
class Statement:
    # The same statement for each database, so that the two can be read side
    # by side. sqlite is for the SQLite file, t_sql for SQL Server.
    sqlite: str
    t_sql: str


def sql_for(connection: DatabaseConnection, statement: Statement) -> str:
    if isinstance(connection, sqlite3.Connection):
        return statement.sqlite
    return statement.t_sql


def connect(database_file: Path, check_same_thread: bool = True) -> sqlite3.Connection:
    database_file.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_file, check_same_thread=check_same_thread)
    # SQLite does not check foreign keys unless each connection asks for it.
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row
    return connection


def create_tables(connection: sqlite3.Connection) -> None:
    # executescript commits by itself before it runs.
    connection.executescript(SCHEMA)


def open_connection(
    settings: Settings, check_same_thread: bool = True
) -> DatabaseConnection:
    """Open a connection to the database that the settings name."""
    if settings.database_server is None:
        return connect(settings.database_file, check_same_thread=check_same_thread)
    # check_same_thread is a rule of sqlite3 only. The driver of SQL Server
    # lets a connection move between threads, as long as two threads do not
    # use it at the same time.
    return connect_to_sql_server(settings)


def prepare_tables(connection: DatabaseConnection) -> None:
    """Make the SQLite tables, or check that the SQL Server tables are there."""
    if isinstance(connection, sqlite3.Connection):
        create_tables(connection)
    else:
        check_sql_server_tables(connection)


def check_sql_server_tables(connection: mssql_python.Connection) -> None:
    # The identity of the application may only read and write data, so it
    # cannot make a table. A person makes them once with the script.
    rows = connection.execute(
        "SELECT name FROM sys.tables "
        "WHERE schema_id = SCHEMA_ID(N'dbo') AND name IN (N'users', N'conversations')"
    ).fetchall()
    found = {row["name"] for row in rows}
    missing = [name for name in ("users", "conversations") if name not in found]
    # A plain SELECT also opens a transaction, because the driver does not
    # commit by itself. Ending it here leaves the connection clean.
    connection.rollback()
    if missing:
        raise MissingTablesError(
            f"The database lacks the table(s) {', '.join(missing)}. "
            f"An administrator makes them by running {SQL_SERVER_TABLES_SCRIPT} "
            "on the database once."
        )


@contextmanager
def transaction(connection: DatabaseConnection) -> Iterator[None]:
    """Commit when the block ends without an error, roll back when it ends with one."""
    if isinstance(connection, sqlite3.Connection):
        # sqlite3 does exactly this with "with connection".
        with connection:
            yield
        return
    # The driver of SQL Server also closes the connection at the end of
    # "with connection", and the connection belongs to the whole request.
    # So it is done by hand here.
    try:
        yield
    except BaseException:
        connection.rollback()
        raise
    connection.commit()


def connect_to_sql_server(settings: Settings) -> mssql_python.Connection:
    # The driver keeps a pool of open connections by default, and a pooled
    # connection stays open for minutes after the request has ended. An open
    # connection keeps the free database awake and uses up its free amount
    # of use, so the pool is turned off. Each request opens its own
    # connection, and closing it really closes it.
    mssql_python.pooling(enabled=False)

    connection_text = sql_server_connection_text(settings)
    attributes: dict[int, int | str | bytes] = {}
    if settings.database_sign_in in ("managed_identity", "azure_cli"):
        token = token_keeper_for(
            settings.database_sign_in,
            settings.database_identity_client_id,
            settings.database_access_scope,
        ).current_token()
        attributes[ConstantsDDBC.SQL_COPT_SS_ACCESS_TOKEN.value] = token_structure(
            token
        )

    def connect_once() -> mssql_python.Connection:
        return mssql_python.connect(connection_text, attrs_before=attributes or None)

    return keep_trying_to_connect(connect_once, settings.database_connect_wait_seconds)


def sql_server_connection_text(settings: Settings) -> str:
    # Never logged and never put into an error message, because with the
    # sign-in "password" it holds the password.
    if settings.database_server is None or settings.database_name is None:
        raise ValueError("The settings name no database server.")
    trust = "yes" if settings.database_trust_server_certificate else "no"
    text = (
        f"Server={quoted(settings.database_server)};"
        f"Database={quoted(settings.database_name)};"
        f"Encrypt=yes;TrustServerCertificate={trust};"
    )
    if settings.database_sign_in == "password":
        if settings.database_user is None or settings.database_password is None:
            raise ValueError("The sign-in 'password' needs a user and a password.")
        text += (
            f"UID={quoted(settings.database_user)};"
            f"PWD={quoted(settings.database_password.get_secret_value())};"
        )
    return text


def quoted(value: str) -> str:
    # In a connection text, a value in braces may hold ";" and "=". A closing
    # brace inside it is written twice.
    return "{" + value.replace("}", "}}") + "}"


def token_structure(token: str) -> bytes:
    # The form in which the ODBC driver takes a token: its length in bytes,
    # then the token as UTF-16 text.
    raw = token.encode("utf-16-le")
    return struct.pack(f"<I{len(raw)}s", len(raw), raw)


class TokenKeeper:
    """Keeps one token of Microsoft Entra and asks for a new one shortly before it expires."""

    def __init__(self, credential: TokenCredential, scope: str) -> None:
        self._credential = credential
        self._scope = scope
        # Requests run in several threads. The lock lets only one of them ask
        # for a new token at a time.
        self._lock = threading.Lock()
        self._token: AccessToken | None = None

    def current_token(self) -> str:
        with self._lock:
            if (
                self._token is None
                or self._token.expires_on - time.time() < TOKEN_RENEW_SECONDS
            ):
                self._token = self._credential.get_token(self._scope)
            return self._token.token


# One keeper for each way of signing in, for the whole process, so that a
# request uses the token that is kept and does not ask for one over the
# network.
@lru_cache
def token_keeper_for(sign_in: str, client_id: str | None, scope: str) -> TokenKeeper:
    credential: TokenCredential
    if sign_in == "managed_identity":
        credential = ManagedIdentityCredential(client_id=client_id)
    else:
        credential = AzureCliCredential()
    return TokenKeeper(credential, scope)


def is_database_waking(error: mssql_python.Error) -> bool:
    # The driver's own list of SQLSTATE codes that are worth another try,
    # such as a timeout or a link that could not be made, and the error
    # numbers of Azure SQL Database above. A wrong password or a database
    # that does not exist is not in either, so it fails at once.
    return (
        error.sqlstate in DEFAULT_RETRIABLE_SQLSTATES
        or error.native_error in WAKING_ERROR_NUMBERS
    )


def keep_trying_to_connect[ConnectionType](
    connect_once: Callable[[], ConnectionType],
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> ConnectionType:
    # The driver has a retry policy of its own, but it counts tries, not
    # time, and waits a random part of each pause. A time limit is what the
    # setting means, so the loop is written here. Only the connection is
    # tried again, never a statement: a statement may have changed data
    # before it failed.
    deadline = clock() + wait_seconds
    while True:
        try:
            return connect_once()
        except mssql_python.Error as error:
            remaining = deadline - clock()
            if not is_database_waking(error) or remaining <= 0:
                raise
            # The message names the codes only. The text of the error is left
            # out, so that nothing from the connection text can reach the log.
            logger.warning(
                "The database is not available yet (SQLSTATE %s, error %s). "
                "Trying again for up to %.0f more seconds.",
                error.sqlstate,
                error.native_error,
                remaining,
            )
            sleep(min(PAUSE_BETWEEN_TRIES_SECONDS, remaining))
