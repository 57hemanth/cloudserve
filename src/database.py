"""SQLite locally; transactional Postgres for shared serverless state."""
import sqlite3
from pathlib import Path


class PostgresConnection:
    def __init__(self, url):
        import psycopg
        self.db = psycopg.connect(url, connect_timeout=10)

    def execute(self, sql, parameters=()):
        import psycopg
        try:
            # SQL is application-owned; user values always remain bound parameters.
            return self.db.execute(sql.replace('?', '%s'), parameters)
        except psycopg.IntegrityError as exc:
            raise sqlite3.IntegrityError('Database constraint rejected the operation') from exc

    def __enter__(self):
        return self

    def __exit__(self, kind, value, traceback):
        try:
            if kind is None:
                self.db.commit()
            else:
                self.db.rollback()
        finally:
            self.db.close()


def connect(path: Path, database_url: str = ''):
    if database_url:
        return PostgresConnection(database_url)
    db = sqlite3.connect(path, timeout=15)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA synchronous=FULL')
    return db
