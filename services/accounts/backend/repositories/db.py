# File: db.py
# Description: SQLite database connection
# Author: Prashant Tawde

import os
import sqlite3

def get_db():
    connection = sqlite3.connect(os.environ["DATABASE_PATH"])
    connection.execute("PRAGMA foreign_keys = ON")
    return connection