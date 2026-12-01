# File: seed.py
# Description: Initialize the accounts database and seed development users.
# Author: NexusLocker project team (individual author unlisted)

import os
import sqlite3
from pathlib import Path

from werkzeug.security import generate_password_hash

schema_path = Path(__file__).with_name("schema.sql")
database_path = os.environ["DATABASE_PATH"]

# Supply this only when initializing development users.
password = os.environ["DEV_SEED_PASSWORD"]

users = [
    (
        "customer@example.com",
        "Demo",
        "Customer",
        0,
        generate_password_hash(password),
    ),
    (
        "admin@example.com",
        "Demo",
        "Admin",
        1,
        generate_password_hash(password),
    ),
]

connection = sqlite3.connect(database_path)

try:
    with connection:
        connection.executescript(schema_path.read_text())

        connection.executemany(
            """
            INSERT INTO users (
                email,
                first_name,
                last_name,
                is_admin,
                password_hash
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(email) DO NOTHING
            """,
            users,
        )
finally:
    connection.close()