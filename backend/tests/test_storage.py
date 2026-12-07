# Tests of the two tables through the public functions of
# backend/app/users.py and backend/app/conversations.py. Each test runs once
# against the SQLite file and once against a SQL Server. The SQL Server half
# is skipped when POC_TEST_DATABASE_SERVER is not set. When it is set, a
# connection that fails is an error, not a skip.
#
# The same tests on both databases show that the two sets of SQL behave the
# same. The job "storage-on-sql-server" of .github/workflows/checks.yml runs
# them against a SQL Server in a container.
import re
import secrets
import sqlite3
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import mssql_python
import pytest
from conftest import bearer
from fastapi.testclient import TestClient
from sql_server_for_tests import (
    SKIP_REASON,
    drop_tables,
    is_test_database_set,
    make_tables_anew,
    settings_of_test_database,
    variables_of_test_database,
)

from app.conversations import (
    Conversation,
    create_conversation,
    find_conversation,
    list_conversations,
    record_message,
)
from app.database import (
    DatabaseConnection,
    MissingTablesError,
    connect,
    create_tables,
    open_connection,
)
from app.main import app
from app.users import (
    LARGEST_USER_ID,
    LONGEST_USERNAME,
    InvalidUserError,
    UserExistsError,
    authenticate,
    create_user,
    get_user_by_id,
)

DATABASES = [
    pytest.param("sqlite", id="sqlite"),
    pytest.param(
        "sql_server",
        id="sql_server",
        marks=pytest.mark.skipif(not is_test_database_set(), reason=SKIP_REASON),
    ),
]

# How the API writes a time: UTC, with the fraction of a second only when it
# is not zero.
API_TIME_FORM = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z")

# The clock of a database server may differ a little from the clock of the
# computer that runs the tests.
CLOCK_DIFFERENCE = timedelta(minutes=5)


@pytest.fixture(params=DATABASES)
def connection(
    request: pytest.FixtureRequest, database_file: Path
) -> Iterator[DatabaseConnection]:
    if request.param == "sqlite":
        sqlite_connection = connect(database_file)
        create_tables(sqlite_connection)
        yield sqlite_connection
        sqlite_connection.close()
        return
    settings = settings_of_test_database(database_file)
    server_connection = open_connection(settings)
    assert isinstance(server_connection, mssql_python.Connection)
    make_tables_anew(server_connection)
    yield server_connection
    server_connection.close()


def new_password() -> str:
    return secrets.token_urlsafe(16)


def new_conversation_id() -> str:
    # The same form as the ids that the agent module makes.
    return secrets.token_hex(16)


def set_last_active_at(
    connection: DatabaseConnection, conversation_id: str, moment: datetime
) -> None:
    # The test writes a time directly, in the form that each table stores.
    if isinstance(connection, sqlite3.Connection):
        text = (
            moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"
        )
        with connection:
            connection.execute(
                "UPDATE conversations SET last_active_at = ? WHERE id = ?",
                (text, conversation_id),
            )
    else:
        connection.execute(
            "UPDATE dbo.conversations SET last_active_at = ? WHERE id = ?",
            (moment.replace(tzinfo=None), conversation_id),
        )
        connection.commit()


# Users


def test_a_user_name_loses_the_white_space_around_it(
    connection: DatabaseConnection,
) -> None:
    password = new_password()
    user_id = create_user(connection, "  alice \t", password)

    user = authenticate(connection, " alice ", password)

    assert user is not None
    assert user.id == user_id
    assert user.username == "alice"
    assert get_user_by_id(connection, user_id) == user


@pytest.mark.parametrize("username", ["", "   "])
def test_an_empty_name_is_refused(
    connection: DatabaseConnection, username: str
) -> None:
    with pytest.raises(InvalidUserError):
        create_user(connection, username, new_password())


def test_an_empty_password_is_refused(connection: DatabaseConnection) -> None:
    with pytest.raises(InvalidUserError):
        create_user(connection, "alice", "")
    assert authenticate(connection, "alice", "") is None


def test_a_second_user_with_the_same_name_is_refused(
    connection: DatabaseConnection,
) -> None:
    password = new_password()
    first_id = create_user(connection, "alice", password)

    with pytest.raises(UserExistsError):
        create_user(connection, "alice", new_password())

    # The failed insert was rolled back, so the connection takes the next one.
    second_id = create_user(connection, "bob", new_password())
    assert second_id != first_id
    user = authenticate(connection, "alice", password)
    assert user is not None
    assert user.id == first_id


def test_names_that_differ_only_in_case_are_two_users(
    connection: DatabaseConnection,
) -> None:
    lower_password = new_password()
    upper_password = new_password()

    lower_id = create_user(connection, "alice", lower_password)
    upper_id = create_user(connection, "Alice", upper_password)

    assert lower_id != upper_id
    lower = authenticate(connection, "alice", lower_password)
    upper = authenticate(connection, "Alice", upper_password)
    assert lower is not None and lower.username == "alice"
    assert upper is not None and upper.username == "Alice"
    assert authenticate(connection, "alice", upper_password) is None
    assert authenticate(connection, "ALICE", lower_password) is None


def test_a_name_of_the_longest_length_is_stored_whole(
    connection: DatabaseConnection,
) -> None:
    # Also shows that LONGEST_USERNAME in the code is not larger than the
    # column of the T-SQL script. The check at the end shows that it is not
    # smaller either, so the two numbers cannot drift apart.
    password = new_password()
    name = "a" * LONGEST_USERNAME

    user_id = create_user(connection, name, password)

    user = authenticate(connection, name, password)
    assert user is not None
    assert user.id == user_id
    assert user.username == name
    if isinstance(connection, mssql_python.Connection):
        # COL_LENGTH gives bytes, and NVARCHAR takes two bytes for each code
        # unit.
        row = connection.execute(
            "SELECT COL_LENGTH('dbo.users', 'username') / 2 AS longest"
        ).fetchone()
        assert row is not None
        assert row["longest"] == LONGEST_USERNAME


def test_a_name_with_emoji_counts_two_for_each_emoji(
    connection: DatabaseConnection,
) -> None:
    # An emoji is one character in Python and two UTF-16 code units in an
    # NVARCHAR column. Both databases follow the rule of the column.
    password = new_password()
    name = "\N{GRINNING FACE}" * (LONGEST_USERNAME // 2)

    create_user(connection, name, password)

    user = authenticate(connection, name, password)
    assert user is not None
    assert user.username == name
    with pytest.raises(InvalidUserError):
        create_user(connection, name + "a", new_password())


def test_a_name_longer_than_the_longest_is_refused(
    connection: DatabaseConnection,
) -> None:
    name = "a" * (LONGEST_USERNAME + 1)

    with pytest.raises(InvalidUserError):
        create_user(connection, name, new_password())

    assert authenticate(connection, name, "") is None


@pytest.mark.parametrize(
    "user_id",
    [12345, LARGEST_USER_ID, LARGEST_USER_ID + 1, 10**30],
    ids=["unknown", "largest", "one too large", "far too large"],
)
def test_an_id_with_no_user_gives_none(
    connection: DatabaseConnection, user_id: int
) -> None:
    create_user(connection, "alice", new_password())

    assert get_user_by_id(connection, user_id) is None


# Conversations


def test_a_new_conversation_has_equal_times_in_utc_and_no_title(
    connection: DatabaseConnection,
) -> None:
    user_id = create_user(connection, "alice", new_password())
    conversation_id = new_conversation_id()
    before = datetime.now(UTC)

    conversation = create_conversation(connection, conversation_id, user_id)

    assert conversation.id == conversation_id
    assert conversation.title is None
    assert conversation.created_at == conversation.last_active_at
    assert conversation.created_at.utcoffset() == timedelta(0)
    assert abs(conversation.created_at - before) < CLOCK_DIFFERENCE
    # What the list gives is what the insert gave.
    assert list_conversations(connection, user_id) == [conversation]


def test_a_time_keeps_its_milliseconds(connection: DatabaseConnection) -> None:
    user_id = create_user(connection, "alice", new_password())
    conversation_id = new_conversation_id()
    create_conversation(connection, conversation_id, user_id)
    moment = datetime(2026, 1, 2, 10, 0, 0, 123_000, tzinfo=UTC)

    set_last_active_at(connection, conversation_id, moment)

    found = find_conversation(connection, conversation_id, user_id)
    assert found is not None
    assert found.last_active_at == moment
    # The same text in the answer of the API as before this change.
    answer = found.model_dump(mode="json")
    assert answer["last_active_at"] == "2026-01-02T10:00:00.123000Z"


def test_the_first_message_sets_the_title_once_and_moves_the_time(
    connection: DatabaseConnection,
) -> None:
    user_id = create_user(connection, "alice", new_password())
    conversation_id = new_conversation_id()
    created = create_conversation(connection, conversation_id, user_id)
    long_ago = datetime(2026, 1, 1, 10, 0, 0, tzinfo=UTC)
    set_last_active_at(connection, conversation_id, long_ago)

    record_message(connection, conversation_id, "Plans for the weekend")
    after_first = find_conversation(connection, conversation_id, user_id)
    record_message(connection, conversation_id, "Something else")
    after_second = find_conversation(connection, conversation_id, user_id)

    assert after_first is not None and after_second is not None
    assert after_first.title == "Plans for the weekend"
    assert after_second.title == "Plans for the weekend"
    assert after_first.last_active_at > long_ago
    assert after_second.last_active_at >= after_first.last_active_at
    assert after_second.created_at == created.created_at


def test_the_list_is_ordered_by_the_last_activity_and_then_by_insertion(
    connection: DatabaseConnection,
) -> None:
    user_id = create_user(connection, "alice", new_password())
    first, second, third, fourth = (new_conversation_id() for _ in range(4))
    for conversation_id in (first, second, third, fourth):
        create_conversation(connection, conversation_id, user_id)
    # The times differ from the order of insertion. The third and the fourth
    # have the same time, so the one inserted later must come first.
    times = {
        first: datetime(2026, 1, 3, 10, tzinfo=UTC),
        second: datetime(2026, 1, 1, 10, tzinfo=UTC),
        third: datetime(2026, 1, 2, 10, tzinfo=UTC),
        fourth: datetime(2026, 1, 2, 10, tzinfo=UTC),
    }
    for conversation_id, moment in times.items():
        set_last_active_at(connection, conversation_id, moment)

    listed = [entry.id for entry in list_conversations(connection, user_id)]

    assert listed == [first, fourth, third, second]


def test_a_conversation_of_another_user_is_not_found(
    connection: DatabaseConnection,
) -> None:
    alice_id = create_user(connection, "alice", new_password())
    bob_id = create_user(connection, "bob", new_password())
    alices = new_conversation_id()
    create_conversation(connection, alices, alice_id)

    assert find_conversation(connection, alices, bob_id) is None
    assert find_conversation(connection, alices.upper(), alice_id) is None
    assert find_conversation(connection, new_conversation_id(), alice_id) is None
    assert list_conversations(connection, bob_id) == []
    found = find_conversation(connection, alices, alice_id)
    assert found is not None and found.id == alices


@pytest.mark.parametrize("ending", [" ", "  ", "\t"], ids=["space", "two", "tab"])
def test_an_id_with_white_space_after_it_is_not_found(
    connection: DatabaseConnection, ending: str
) -> None:
    # SQL Server ignores spaces at the end when it compares with "=".
    user_id = create_user(connection, "alice", new_password())
    conversation_id = new_conversation_id()
    create_conversation(connection, conversation_id, user_id)

    assert find_conversation(connection, conversation_id + ending, user_id) is None


@pytest.mark.parametrize("ending", [" ", "  ", "\t"], ids=["space", "two", "tab"])
def test_record_message_with_white_space_after_the_id_changes_no_row(
    connection: DatabaseConnection, ending: str
) -> None:
    user_id = create_user(connection, "alice", new_password())
    conversation_id = new_conversation_id()
    create_conversation(connection, conversation_id, user_id)
    long_ago = datetime(2026, 1, 1, 10, 0, 0, tzinfo=UTC)
    set_last_active_at(connection, conversation_id, long_ago)
    before = find_conversation(connection, conversation_id, user_id)

    record_message(connection, conversation_id + ending, "Plans for the weekend")

    after = find_conversation(connection, conversation_id, user_id)
    assert after is not None
    assert after == before
    assert after.title is None
    assert after.last_active_at == long_ago


def test_a_conversation_needs_a_user_that_exists(
    connection: DatabaseConnection,
) -> None:
    with pytest.raises((sqlite3.IntegrityError, mssql_python.IntegrityError)):
        create_conversation(connection, new_conversation_id(), 12345)

    assert list_conversations(connection, 12345) == []


# Through the API


@pytest.fixture(params=DATABASES)
def application_database(
    request: pytest.FixtureRequest,
    database_file: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Callable[[], DatabaseConnection]]:
    # Points the application at the database of the test, and gives the test
    # a way to open its own connection to the same database.
    if request.param == "sqlite":
        yield lambda: connect(database_file)
        return
    for name, value in variables_of_test_database().items():
        monkeypatch.setenv(name, value)
    settings = settings_of_test_database(database_file)
    setup_connection = open_connection(settings)
    assert isinstance(setup_connection, mssql_python.Connection)
    make_tables_anew(setup_connection)
    setup_connection.close()
    yield lambda: open_connection(settings)


def test_sign_in_start_and_list_through_the_api(
    application_database: Callable[[], DatabaseConnection],
) -> None:
    with TestClient(app) as client:
        password = new_password()
        connection = application_database()
        create_user(connection, "alice", password)
        connection.close()

        signed_in = client.post(
            "/login/access-token", data={"username": "alice", "password": password}
        )
        assert signed_in.status_code == 200, signed_in.text
        token = signed_in.json()["access_token"]
        wrong = client.post(
            "/login/access-token", data={"username": "Alice", "password": password}
        )
        assert wrong.status_code == 400

        started = client.post("/conversations", headers=bearer(token))
        assert started.status_code == 201, started.text
        conversation: dict[str, Any] = started.json()
        listed = client.get("/conversations", headers=bearer(token))

    assert conversation["title"] is None
    assert conversation["created_at"] == conversation["last_active_at"]
    assert API_TIME_FORM.fullmatch(conversation["created_at"])
    assert listed.status_code == 200
    assert listed.json() == {"conversations": [conversation]}
    Conversation.model_validate(conversation)


@pytest.mark.skipif(not is_test_database_set(), reason=SKIP_REASON)
def test_the_start_stops_when_the_tables_are_missing(
    database_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name, value in variables_of_test_database().items():
        monkeypatch.setenv(name, value)
    settings = settings_of_test_database(database_file)
    setup_connection = open_connection(settings)
    assert isinstance(setup_connection, mssql_python.Connection)
    drop_tables(setup_connection)
    setup_connection.close()

    with (
        pytest.raises(MissingTablesError, match="azure_sql_tables.sql"),
        TestClient(app),
    ):
        pass
