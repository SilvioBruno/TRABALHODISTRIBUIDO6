
import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "data/streaming.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
