import secrets
import sqlite3

import mssql_python
from pydantic import BaseModel

from app.database import DatabaseConnection, Statement, sql_for, transaction
from app.security import hash_password, verify_password

# users.id is a signed 64-bit number in both databases: a SQLite INTEGER, and
# a BIGINT in SQL Server.
LARGEST_USER_ID = 2**63 - 1

# The column users.username of SQL Server is NVARCHAR(100), in
# backend/sql/azure_sql_tables.sql. NVARCHAR counts UTF-16 code units, not
# characters: a character outside the Basic Multilingual Plane, such as most
# emoji, takes two. The same rule holds for SQLite, so that a name that one
# database takes is never refused by the other. A test stores a name of
# exactly this length in both databases.
LONGEST_USERNAME = 100

INSERT_USER = Statement(
    sqlite="INSERT INTO users (username, password_hash) VALUES (?, ?) RETURNING id",
    t_sql=(
        "INSERT INTO dbo.users (username, password_hash) "
        "OUTPUT inserted.id VALUES (?, ?)"
    ),
)
SELECT_USER_BY_NAME = Statement(
    sqlite="SELECT id, username, password_hash FROM users WHERE username = ?",
    t_sql="SELECT id, username, password_hash FROM dbo.users WHERE username = ?",
)
SELECT_USER_BY_ID = Statement(
    sqlite="SELECT id, username FROM users WHERE id = ?",
    t_sql="SELECT id, username FROM dbo.users WHERE id = ?",
)


class InvalidUserError(ValueError):
    pass


class UserExistsError(Exception):
    pass


class User(BaseModel):
    # Never holds the password hash, so the hash cannot reach an answer of the API.
    id: int
    username: str


# Checked against when the user name is unknown, so that the answer takes
# about as long as for a known name. Unlike the template, which writes a fixed
# hash into the code, this one is made at start-up by the project's own
# hasher, so its cost settings always match those of the real hashes.
DUMMY_HASH = hash_password(secrets.token_urlsafe(32))


def utf16_length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def create_user(connection: DatabaseConnection, username: str, password: str) -> int:
    username = username.strip()
    if not username:
        raise InvalidUserError("The user name must not be empty.")
    if utf16_length(username) > LONGEST_USERNAME:
        raise InvalidUserError(
            f"The user name must not be longer than {LONGEST_USERNAME} characters."
        )
    if not password:
        raise InvalidUserError("The password must not be empty.")

    try:
        with transaction(connection):
            row = connection.execute(
                sql_for(connection, INSERT_USER),
                (username, hash_password(password)),
            ).fetchone()
    except (sqlite3.IntegrityError, mssql_python.IntegrityError) as error:
        # The only constraint an insert with both values can break is the
        # UNIQUE rule on username.
        raise UserExistsError(f"The user {username!r} already exists.") from error

    if row is None:
        raise RuntimeError("The database gave no id for the new user.")
    user_id: int = row["id"]
    return user_id


def authenticate(
    connection: DatabaseConnection, username: str, password: str
) -> User | None:
    """Return the user if the name and the password match, otherwise None."""
    # The name is stored without the white space around it; see create_user.
    username = username.strip()
    row = connection.execute(
        sql_for(connection, SELECT_USER_BY_NAME), (username,)
    ).fetchone()
    if row is None:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    return User(id=row["id"], username=row["username"])


def get_user_by_id(connection: DatabaseConnection, user_id: int) -> User | None:
    # Both drivers raise an error for a number that does not fit in the
    # column. No such id can be in the table.
    if user_id > LARGEST_USER_ID:
        return None
    row = connection.execute(
        sql_for(connection, SELECT_USER_BY_ID), (user_id,)
    ).fetchone()
    if row is None:
        return None
    return User(id=row["id"], username=row["username"])
