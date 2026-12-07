-- The two tables of the product in Azure SQL Database, or in another SQL Server.
--
-- An administrator runs this script once on the database, for example in the
-- query editor of the Azure portal. The application never makes or changes a
-- table there: its identity may only read and write data. At its start it
-- checks that both tables are there.
--
-- The script is one batch with no GO, and it can run twice with no harm: a
-- table that is there already is left alone, with its data.
--
-- The same tables for the SQLite file are in backend/app/database.py. The
-- SQL statements for both databases are in backend/app/users.py and
-- backend/app/conversations.py.

IF OBJECT_ID(N'dbo.users', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.users (
        -- BIGINT, a signed 64-bit number, as an INTEGER of SQLite, so that
        -- the largest id is the same in both databases.
        id            BIGINT IDENTITY(1, 1) NOT NULL
                      CONSTRAINT users_primary_key PRIMARY KEY,
        -- NVARCHAR holds any Unicode text. The length is LONGEST_USERNAME in
        -- backend/app/users.py, which refuses a longer name before it gets
        -- here; a test stores a name of exactly this length.
        -- The default collation of the database does not tell upper case
        -- from lower case, and SQLite does. A binary collation compares the
        -- characters exactly, as SQLite does, so "Alice" and "alice" are two
        -- users, and the UNIQUE rule follows the same comparison.
        -- One difference stays: SQL Server ignores spaces at the end when it
        -- compares, with any collation. The application removes the white
        -- space around a name before it reaches a statement, so no stored
        -- name and no name that is looked for ends with a space.
        username      NVARCHAR(100) COLLATE Latin1_General_100_BIN2 NOT NULL
                      CONSTRAINT users_username_unique UNIQUE,
        -- An Argon2 hash is plain ASCII of about 100 characters.
        password_hash VARCHAR(255) NOT NULL,
        -- In UTC, to the second, as in SQLite.
        created_at    DATETIME2(0) NOT NULL
                      CONSTRAINT users_created_at_default DEFAULT SYSUTCDATETIME()
    );
END;

IF OBJECT_ID(N'dbo.conversations', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.conversations (
        -- The same value as the id of the session that the agent module
        -- makes: 32 small hexadecimal characters. A binary collation compares
        -- it exactly, as SQLite does, so an id in capitals is another id.
        -- SQL Server still ignores spaces at the end when it compares, so the
        -- statements that look for an id also compare its length in bytes:
        -- see backend/app/conversations.py.
        id               NVARCHAR(32) COLLATE Latin1_General_100_BIN2 NOT NULL
                         CONSTRAINT conversations_primary_key PRIMARY KEY,
        user_id          BIGINT NOT NULL
                         CONSTRAINT conversations_user_id_foreign_key
                         REFERENCES dbo.users (id),
        -- Empty until the first message. MAX, because the length of a title
        -- comes from a setting of the application.
        title            NVARCHAR(MAX) NULL,
        -- In UTC with milliseconds, because the list is ordered by
        -- last_active_at and whole seconds would often be equal.
        -- The application writes both times of a new row from one value, so
        -- that they are equal. The defaults are for a row written by hand.
        created_at       DATETIME2(3) NOT NULL
                         CONSTRAINT conversations_created_at_default
                         DEFAULT SYSUTCDATETIME(),
        last_active_at   DATETIME2(3) NOT NULL
                         CONSTRAINT conversations_last_active_at_default
                         DEFAULT SYSUTCDATETIME(),
        -- The order in which the rows were inserted. Of two conversations
        -- with the same time of the last activity, the list shows the one
        -- inserted later first. SQLite uses its rowid for this.
        insertion_number BIGINT IDENTITY(1, 1) NOT NULL
    );
END;
