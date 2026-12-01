# File: seed.py
# Description: Initialize the orders database schema.
# Author: NexusLocker project team (individual author unlisted)

import os
import sqlite3
from pathlib import Path

schema_path = Path(__file__).with_name("schema.sql")
database_path = os.environ["DATABASE_PATH"]

connection = sqlite3.connect(database_path)

try:
    connection.executescript(schema_path.read_text())
finally:
    connection.close()