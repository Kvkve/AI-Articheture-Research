from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel

from app.database import DatabaseConnection, Statement, sql_for, transaction

# A new conversation has the same value in both of its times. In SQLite they
# come from the defaults of the table, because SQLite gives 'now' one value
# for the whole of one statement. SQL Server does not promise that for two
# calls of SYSUTCDATETIME(), so the statement calls it once and writes the
# value into both columns.
INSERT_CONVERSATION = Statement(
    sqlite=(
        "INSERT INTO conversations (id, user_id) VALUES (?, ?) "
        "RETURNING id, title, created_at, last_active_at"
    ),
    t_sql=(
        "INSERT INTO dbo.conversations (id, user_id, created_at, last_active_at) "
        "OUTPUT inserted.id, inserted.title, inserted.created_at, "
        "inserted.last_active_at "
        "SELECT ?, ?, now.value, now.value "
        "FROM (SELECT SYSUTCDATETIME() AS value) AS now"
    ),
)

# Of two rows with the same time of the last activity, the one inserted later
# comes first. A time cannot break that tie for two rows made in the same
# millisecond. In SQLite, rowid is the number SQLite gives each row as it is
# inserted, so a row made later has a larger one. The table of SQL Server
# has a column for this, insertion_number.
LIST_CONVERSATIONS = Statement(
    sqlite=(
        "SELECT id, title, created_at, last_active_at FROM conversations "
        "WHERE user_id = ? "
        "ORDER BY last_active_at DESC, rowid DESC"
    ),
    t_sql=(
        "SELECT id, title, created_at, last_active_at FROM dbo.conversations "
        "WHERE user_id = ? "
        "ORDER BY last_active_at DESC, insertion_number DESC"
    ),
)

# One query with both conditions. A conversation of another user and an id
# that no conversation has both give no row, so the caller cannot tell them
# apart.
#
# The id must match exactly. SQL Server ignores spaces at the end of a text
# when it compares with "=", even with a binary collation, so "abc " would
# find the row of "abc"; SQLite would not. DATALENGTH counts the bytes, spaces
# at the end too, so the second condition refuses such an id. The id is put
# into a variable first, so that the statement takes the same parameters, in
# the same order, as the one of SQLite.
FIND_CONVERSATION = Statement(
    sqlite=(
        "SELECT id, title, created_at, last_active_at FROM conversations "
        "WHERE id = ? AND user_id = ?"
    ),
    t_sql=(
        "DECLARE @id NVARCHAR(MAX) = ?, @user_id BIGINT = ?; "
        "SELECT id, title, created_at, last_active_at FROM dbo.conversations "
        "WHERE id = @id AND DATALENGTH(id) = DATALENGTH(@id) "
        "AND user_id = @user_id"
    ),
)

# Sets the time of the last activity to now, in the same form as the default
# of the table, and writes the title only when the row has none. COALESCE
# keeps the title that is there, so only the first message of a conversation
# sets it. The id must match exactly, with the same second condition as in
# FIND_CONVERSATION above.
RECORD_MESSAGE = Statement(
    sqlite=(
        "UPDATE conversations "
        "SET last_active_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now'), "
        "title = COALESCE(title, ?) "
        "WHERE id = ?"
    ),
    t_sql=(
        "DECLARE @title NVARCHAR(MAX) = ?, @id NVARCHAR(MAX) = ?; "
        "UPDATE dbo.conversations "
        "SET last_active_at = SYSUTCDATETIME(), "
        "title = COALESCE(title, @title) "
        "WHERE id = @id AND DATALENGTH(id) = DATALENGTH(@id)"
    ),
)


class Conversation(BaseModel):
    # The id is also the id of the conversation's session in the agent module.
    id: str
    # None until the first message of the conversation, which sets it.
    title: str | None
    # Both tables store these in UTC. Typed as datetime, the generated API
    # documentation marks them as date-time.
    created_at: datetime
    last_active_at: datetime


def in_utc(value: Any) -> Any:
    # SQLite gives a time as text that ends in "Z", which says UTC. SQL Server
    # gives a datetime with no time zone. Marking it as UTC makes the API
    # answer it in the same text form as a time from SQLite.
    if isinstance(value, datetime):
        return value.replace(tzinfo=UTC)
    return value


def _conversation_from(row: Any) -> Conversation:
    return Conversation(
        id=row["id"],
        title=row["title"],
        created_at=in_utc(row["created_at"]),
        last_active_at=in_utc(row["last_active_at"]),
    )


def create_conversation(
    connection: DatabaseConnection, conversation_id: str, user_id: int
) -> Conversation:
    with transaction(connection):
        row = connection.execute(
            sql_for(connection, INSERT_CONVERSATION), (conversation_id, user_id)
        ).fetchone()
    return _conversation_from(row)


def list_conversations(
    connection: DatabaseConnection, user_id: int
) -> list[Conversation]:
    rows = connection.execute(
        sql_for(connection, LIST_CONVERSATIONS), (user_id,)
    ).fetchall()
    return [_conversation_from(row) for row in rows]


def find_conversation(
    connection: DatabaseConnection, conversation_id: str, user_id: int
) -> Conversation | None:
    row = connection.execute(
        sql_for(connection, FIND_CONVERSATION), (conversation_id, user_id)
    ).fetchone()
    if row is None:
        return None
    return _conversation_from(row)


def make_title(text: str, length: int) -> str:
    # split() with no argument splits at every run of white space, line
    # breaks too, and drops the white space at both ends. Joining with one
    # space then gives one line, which fits in a list of conversations.
    return " ".join(text.split())[:length]


def record_message(
    connection: DatabaseConnection, conversation_id: str, title: str
) -> None:
    with transaction(connection):
        connection.execute(
            sql_for(connection, RECORD_MESSAGE), (title, conversation_id)
        )
