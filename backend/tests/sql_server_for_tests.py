# What the tests need to run against a SQL Server: the settings of a test
# database, and a way to make its tables anew with the T-SQL script.
#
# The settings come from environment variables that begin with POC_TEST_, not
# POC_, so that a test never reaches the database of the application by
# mistake. With no POC_TEST_DATABASE_SERVER, the tests that need a SQL Server
# are skipped.
import os
from pathlib import Path

import mssql_python
from pydantic_settings import SettingsConfigDict

from app.config import BACKEND_FOLDER, Settings

TABLES_SCRIPT = BACKEND_FOLDER / "sql" / "azure_sql_tables.sql"

SKIP_REASON = (
    "POC_TEST_DATABASE_SERVER is not set, so the tests against SQL Server are skipped."
)


class SettingsOfTestDatabase(Settings):
    # The settings of the application, with their checks, read from the
    # variables that begin with POC_TEST_ instead of POC_.
    model_config = SettingsConfigDict(env_prefix="POC_TEST_", hide_input_in_errors=True)


def is_test_database_set() -> bool:
    return bool(os.environ.get("POC_TEST_DATABASE_SERVER"))


def refuse_unless_test_database(database_name: str | None) -> None:
    # The tests drop both tables. A database whose name does not say that it
    # is for tests is refused before anything is changed.
    if database_name is None or "test" not in database_name.lower():
        raise ValueError(
            f"The database {database_name!r} does not hold the word 'test' in "
            "its name. The tests drop its tables, so they refuse it."
        )


def variables_of_test_database() -> dict[str, str]:
    """The POC_ variables that point the application at the test database."""
    names = (
        "SERVER",
        "NAME",
        "SIGN_IN",
        "IDENTITY_CLIENT_ID",
        "ACCESS_SCOPE",
        "USER",
        "PASSWORD",
        "TRUST_SERVER_CERTIFICATE",
        "CONNECT_WAIT_SECONDS",
    )
    variables = {}
    for name in names:
        value = os.environ.get(f"POC_TEST_DATABASE_{name}")
        if value:
            variables[f"POC_DATABASE_{name}"] = value
    refuse_unless_test_database(variables.get("POC_DATABASE_NAME"))
    return variables


def settings_of_test_database(database_file: Path) -> Settings:
    # The same settings as the application's, read from the POC_TEST_
    # variables. database_file is the test's own file, so that nothing here
    # can name the file of the application.
    settings = SettingsOfTestDatabase(database_file=database_file)
    refuse_unless_test_database(settings.database_name)
    return settings


def drop_tables(connection: mssql_python.Connection) -> None:
    # conversations first, because its rows point at users.
    connection.execute("DROP TABLE IF EXISTS dbo.conversations")
    connection.execute("DROP TABLE IF EXISTS dbo.users")
    connection.commit()


def make_tables_anew(connection: mssql_python.Connection) -> None:
    # Runs the script itself, so the tests also show that it works.
    drop_tables(connection)
    connection.execute(TABLES_SCRIPT.read_text(encoding="utf-8"))
    connection.commit()
