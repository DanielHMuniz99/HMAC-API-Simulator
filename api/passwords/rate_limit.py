import math
import sqlite3
import time
from contextlib import closing
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent.parent / "password_rate_limit.sqlite3"


def seconds_until_allowed():
    with closing(sqlite3.connect(DATABASE_PATH, timeout=1)) as connection:
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS password_rate_limit "
                "(id INTEGER PRIMARY KEY CHECK (id = 1), last_request REAL NOT NULL)"
            )
            connection.execute("BEGIN IMMEDIATE")
            now = time.time()
            row = connection.execute(
                "SELECT last_request FROM password_rate_limit WHERE id = 1"
            ).fetchone()
            if row and now - row[0] < 1:
                return max(1, math.ceil(1 - (now - row[0])))

            connection.execute(
                "INSERT INTO password_rate_limit (id, last_request) VALUES (1, ?) "
                "ON CONFLICT(id) DO UPDATE SET last_request = excluded.last_request",
                (now,),
            )
            return 0
