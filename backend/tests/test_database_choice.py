# Tests of the choice of the database, with no database server: the checks
# of the settings, which database the settings open, the connection text,
# the trying again while a database wakes, the keeping of a token, and the
# refusal of a test database whose name does not say "test".
import secrets
import sqlite3
import struct
import time
from pathlib import Path
from typing import Any

import mssql_python
import pytest
from azure.core.credentials import AccessToken
from pydantic import SecretStr, ValidationError
from sql_server_for_tests import refuse_unless_test_database

from app import database
from app.config import Settings
from app.database import (
    MissingTablesError,
    TokenKeeper,
    keep_trying_to_connect,
    open_connection,
    prepare_tables,
    sql_server_connection_text,
    token_structure,
)

SERVER = "server.example.test"
SCOPE = "https://database.example.test/.default"


def server_settings(**changes: Any) -> Settings:
    values: dict[str, Any] = {
        "database_server": SERVER,
        "database_name": "products-test",
        "database_sign_in": "azure_cli",
    }
    values.update(changes)
    return Settings(**values)


# The settings


def test_with_no_server_the_settings_name_the_sqlite_file() -> None:
    settings = Settings()

    assert settings.database_server is None


@pytest.mark.parametrize(
    ("changes", "named"),
    [
        ({"database_name": None}, "POC_DATABASE_NAME"),
        ({"database_name": ""}, "POC_DATABASE_NAME"),
        ({"database_sign_in": None}, "POC_DATABASE_SIGN_IN"),
        ({"database_sign_in": "password"}, "POC_DATABASE_USER"),
        (
            {"database_sign_in": "password", "database_user": "tester"},
            "POC_DATABASE_PASSWORD",
        ),
        ({"database_user": "tester"}, "POC_DATABASE_USER"),
        (
            {"database_identity_client_id": "a-client-id"},
            "POC_DATABASE_IDENTITY_CLIENT_ID",
        ),
        (
            {"database_server": None, "database_sign_in": None},
            "POC_DATABASE_NAME",
        ),
    ],
)
def test_settings_that_cannot_work_are_refused(
    changes: dict[str, Any], named: str
) -> None:
    with pytest.raises(ValidationError, match=named):
        server_settings(**changes)


@pytest.mark.parametrize("server", ["", "   "])
def test_an_empty_server_means_the_sqlite_file(
    monkeypatch: pytest.MonkeyPatch, database_file: Path, server: str
) -> None:
    monkeypatch.setenv("POC_DATABASE_SERVER", server)

    settings = Settings()

    assert settings.database_server is None
    connection = open_connection(settings)
    assert isinstance(connection, sqlite3.Connection)
    connection.close()


def test_a_sign_in_that_is_not_known_is_refused() -> None:
    with pytest.raises(ValidationError, match="database_sign_in"):
        server_settings(database_sign_in="certificate")


def test_a_refused_setting_does_not_show_the_password() -> None:
    password = secrets.token_urlsafe(16)

    with pytest.raises(ValidationError) as refused:
        server_settings(database_password=SecretStr(password))

    assert password not in str(refused.value)


@pytest.mark.parametrize(
    "changes",
    [
        {},
        {"database_sign_in": "managed_identity"},
        {
            "database_sign_in": "managed_identity",
            "database_identity_client_id": "a-client-id",
        },
        {
            "database_sign_in": "password",
            "database_user": "tester",
            "database_password": SecretStr("a-password"),
        },
    ],
)
def test_settings_that_can_work_are_taken(changes: dict[str, Any]) -> None:
    settings = server_settings(**changes)

    assert settings.database_server == SERVER


def test_the_settings_are_read_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("POC_DATABASE_SERVER", SERVER)
    monkeypatch.setenv("POC_DATABASE_NAME", "products-test")
    monkeypatch.setenv("POC_DATABASE_SIGN_IN", "password")
    monkeypatch.setenv("POC_DATABASE_USER", "tester")
    monkeypatch.setenv("POC_DATABASE_PASSWORD", "a-password")
    monkeypatch.setenv("POC_DATABASE_TRUST_SERVER_CERTIFICATE", "true")
    monkeypatch.setenv("POC_DATABASE_CONNECT_WAIT_SECONDS", "7")

    settings = Settings()

    assert settings.database_sign_in == "password"
    assert settings.database_trust_server_certificate is True
    assert settings.database_connect_wait_seconds == 7
    assert "a-password" not in repr(settings)


# The choice of the database


def test_with_no_server_the_sqlite_file_is_opened(database_file: Path) -> None:
    connection = open_connection(Settings())

    assert isinstance(connection, sqlite3.Connection)
    prepare_tables(connection)
    connection.close()
    assert database_file.exists()


def test_with_a_server_sql_server_is_opened(
    monkeypatch: pytest.MonkeyPatch, database_file: Path
) -> None:
    opened: list[Settings] = []

    def connect_to_sql_server(settings: Settings) -> str:
        opened.append(settings)
        return "a connection to SQL Server"

    monkeypatch.setattr(database, "connect_to_sql_server", connect_to_sql_server)
    settings = server_settings()

    assert open_connection(settings) == "a connection to SQL Server"  # type: ignore[comparison-overlap]
    assert opened == [settings]
    assert not database_file.exists()


def test_the_connection_text_for_a_token() -> None:
    text = sql_server_connection_text(server_settings())

    assert text == (
        "Server={server.example.test};Database={products-test};"
        "Encrypt=yes;TrustServerCertificate=no;"
    )


def test_the_connection_text_for_a_password_quotes_every_value() -> None:
    settings = server_settings(
        database_sign_in="password",
        database_user="tester",
        database_password=SecretStr("pa;ss}word"),
        database_trust_server_certificate=True,
    )

    text = sql_server_connection_text(settings)

    assert text == (
        "Server={server.example.test};Database={products-test};"
        "Encrypt=yes;TrustServerCertificate=yes;"
        "UID={tester};PWD={pa;ss}}word};"
    )


def test_the_token_is_asked_for_the_scope_of_the_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[tuple[str, str | None, str]] = []
    given: list[dict[int, Any]] = []

    class StandInKeeper:
        def current_token(self) -> str:
            return "a-token"

    def token_keeper_for(
        sign_in: str, client_id: str | None, scope: str
    ) -> StandInKeeper:
        asked.append((sign_in, client_id, scope))
        return StandInKeeper()

    def connect(text: str, attrs_before: dict[int, Any]) -> str:
        given.append(attrs_before)
        return "connected"

    monkeypatch.setattr(database, "token_keeper_for", token_keeper_for)
    monkeypatch.setattr(mssql_python, "connect", connect)
    settings = server_settings(database_access_scope=SCOPE)

    assert database.connect_to_sql_server(settings) == "connected"  # type: ignore[comparison-overlap]
    assert asked == [("azure_cli", None, SCOPE)]
    assert list(given[0].values()) == [token_structure("a-token")]


def test_the_pool_of_the_driver_is_off_when_it_connects(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A pooled connection stays open after the request, which keeps the free
    # database awake. The pool is turned on first, as the driver does by
    # itself at its first connection, so the test fails when the backend
    # does not turn it off.
    mssql_python.pooling(enabled=True)
    pool_on_at_connect: list[bool] = []

    def connect(text: str, attrs_before: dict[int, Any] | None) -> str:
        pool_on_at_connect.append(mssql_python.PoolingManager.is_enabled())
        return "connected"

    monkeypatch.setattr(mssql_python, "connect", connect)
    settings = server_settings(
        database_sign_in="password",
        database_user="tester",
        database_password=SecretStr(secrets.token_urlsafe(16)),
    )

    assert database.connect_to_sql_server(settings) == "connected"  # type: ignore[comparison-overlap]
    assert pool_on_at_connect == [False]


def test_a_token_goes_to_the_driver_with_its_length_first() -> None:
    structure = token_structure("abc")

    assert structure == struct.pack("<I", 6) + "abc".encode("utf-16-le")


# Trying again while the database wakes


def waking_error() -> mssql_python.OperationalError:
    # The answer of a paused Azure SQL Database while it wakes.
    return mssql_python.OperationalError(
        driver_error="Database not available",
        ddbc_error="not currently available",
        sqlstate="HY000",
        native_error=40613,
    )


class FakeTime:
    def __init__(self) -> None:
        self.now = 0.0
        self.pauses: list[float] = []

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.pauses.append(seconds)
        self.now += seconds


def failing_then_connecting(
    errors: list[Exception], fake_time: FakeTime, seconds_per_try: float = 1.0
) -> Any:
    tries: list[float] = []

    def connect_once() -> str:
        tries.append(fake_time.now)
        fake_time.now += seconds_per_try
        if errors:
            raise errors.pop(0)
        return "connected"

    connect_once.tries = tries  # type: ignore[attr-defined]
    return connect_once


def test_a_waking_database_is_tried_again_until_it_answers() -> None:
    fake_time = FakeTime()
    connect_once = failing_then_connecting([waking_error(), waking_error()], fake_time)

    connection = keep_trying_to_connect(
        connect_once, 60, sleep=fake_time.sleep, clock=fake_time.clock
    )

    assert connection == "connected"
    assert len(connect_once.tries) == 3
    assert fake_time.pauses == [
        database.PAUSE_BETWEEN_TRIES_SECONDS,
        database.PAUSE_BETWEEN_TRIES_SECONDS,
    ]


def test_a_timeout_of_the_driver_is_tried_again() -> None:
    fake_time = FakeTime()
    timeout = mssql_python.OperationalError(
        driver_error="Login timeout", ddbc_error="timeout", sqlstate="HYT00"
    )
    connect_once = failing_then_connecting([timeout], fake_time)

    assert (
        keep_trying_to_connect(
            connect_once, 60, sleep=fake_time.sleep, clock=fake_time.clock
        )
        == "connected"
    )


def test_the_error_rises_when_the_wait_is_over() -> None:
    fake_time = FakeTime()
    errors: list[Exception] = [waking_error() for _ in range(100)]
    connect_once = failing_then_connecting(errors, fake_time)

    with pytest.raises(mssql_python.OperationalError):
        keep_trying_to_connect(
            connect_once, 20, sleep=fake_time.sleep, clock=fake_time.clock
        )

    # Never past the wait of 20 seconds, but for the last try itself.
    assert connect_once.tries[-1] <= 20
    assert fake_time.now <= 20 + 1
    assert len(connect_once.tries) > 1


def test_with_no_wait_there_is_one_try() -> None:
    fake_time = FakeTime()
    connect_once = failing_then_connecting([waking_error()], fake_time)

    with pytest.raises(mssql_python.OperationalError):
        keep_trying_to_connect(
            connect_once, 0, sleep=fake_time.sleep, clock=fake_time.clock
        )

    assert len(connect_once.tries) == 1


def test_a_wrong_sign_in_is_not_tried_again() -> None:
    fake_time = FakeTime()
    wrong_sign_in = mssql_python.DatabaseError(
        driver_error="Login failed",
        ddbc_error="Login failed for user",
        sqlstate="28000",
        native_error=18456,
    )
    connect_once = failing_then_connecting([wrong_sign_in], fake_time)

    with pytest.raises(mssql_python.DatabaseError):
        keep_trying_to_connect(
            connect_once, 60, sleep=fake_time.sleep, clock=fake_time.clock
        )

    assert len(connect_once.tries) == 1
    assert fake_time.pauses == []


# Keeping a token


class CountingCredential:
    def __init__(self, lifetime_seconds: int) -> None:
        self.lifetime_seconds = lifetime_seconds
        self.scopes: list[str] = []

    def get_token(self, *scopes: str, **options: Any) -> AccessToken:
        self.scopes.extend(scopes)
        expires_on = int(time.time()) + self.lifetime_seconds
        return AccessToken(f"token-{len(self.scopes)}", expires_on)


def test_a_token_is_asked_for_once_and_then_kept() -> None:
    credential = CountingCredential(lifetime_seconds=3600)
    keeper = TokenKeeper(credential, SCOPE)

    first = keeper.current_token()
    second = keeper.current_token()

    assert first == second == "token-1"
    assert credential.scopes == [SCOPE]


def test_a_token_near_its_expiry_is_asked_for_again() -> None:
    credential = CountingCredential(lifetime_seconds=database.TOKEN_RENEW_SECONDS - 10)
    keeper = TokenKeeper(credential, SCOPE)

    assert keeper.current_token() == "token-1"
    assert keeper.current_token() == "token-2"


# The start of the application with SQL Server


class TablesQuery:
    def __init__(self, names: list[str]) -> None:
        self.names = names

    def fetchall(self) -> list[dict[str, str]]:
        return [{"name": name} for name in self.names]


class FakeSqlServerConnection(mssql_python.Connection):
    # Answers the query for the tables with a fixed list, with no server.
    def __init__(self, names: list[str]) -> None:
        self.names = names
        self.rolled_back = False

    def execute(self, sql: str, *args: Any) -> Any:
        return TablesQuery(self.names)

    def rollback(self) -> None:
        self.rolled_back = True

    def __del__(self) -> None:
        pass


def test_missing_tables_stop_the_start_with_the_name_of_the_script() -> None:
    connection = FakeSqlServerConnection(["users"])

    with pytest.raises(MissingTablesError, match="conversations") as refused:
        prepare_tables(connection)

    assert "backend/sql/azure_sql_tables.sql" in str(refused.value)
    assert (
        Path(__file__).parents[2].joinpath(database.SQL_SERVER_TABLES_SCRIPT).exists()
    )


def test_tables_that_are_there_let_the_start_go_on() -> None:
    connection = FakeSqlServerConnection(["users", "conversations"])

    prepare_tables(connection)

    assert connection.rolled_back


# The refusal of a database that is not for tests


@pytest.mark.parametrize("name", ["production", "products", "", None])
def test_a_database_with_no_test_in_its_name_is_refused(name: str | None) -> None:
    with pytest.raises(ValueError, match="test"):
        refuse_unless_test_database(name)


@pytest.mark.parametrize("name", ["products-test", "Products_TEST", "test"])
def test_a_database_with_test_in_its_name_is_taken(name: str) -> None:
    refuse_unless_test_database(name)
