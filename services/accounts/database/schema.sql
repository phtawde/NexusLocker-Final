PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0
        CHECK (is_admin IN (0, 1)),
    password_hash TEXT NOT NULL
);