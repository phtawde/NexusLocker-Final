-- File: schema.sql
-- Description: Create the SQLite tables and indexes used by the Accounts service.
-- Author: NexusLocker project team (individual author unlisted)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0
        CHECK (is_admin IN (0, 1)),
    password_hash TEXT NOT NULL
);