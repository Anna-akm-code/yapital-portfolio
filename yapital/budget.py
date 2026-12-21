"""One local, durable budget. All amounts are integer microdollars."""

import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from uuid import uuid4

INPUT_BYTES = 16_000
OUTPUT_TOKENS = 1_500
STAGE_LIMIT = INPUT_BYTES + OUTPUT_TOKENS + 2048


class Wallet:
    def __init__(self, path: Path, limit: int):
        if type(limit) is not int or limit <= 0:
            raise ValueError("Expected a positive limit")
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self.transaction() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS account (id INTEGER PRIMARY KEY, cap INTEGER, paused INTEGER)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS calls (id TEXT PRIMARY KEY, amount INTEGER, settled INTEGER)"
            )
            db.execute("INSERT OR IGNORE INTO account VALUES (1,?,0)", (limit,))
            if db.execute("SELECT cap FROM account").fetchone()[0] != limit:
                raise ValueError("Budget differs from the original account")

    @contextmanager
    def transaction(self):
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    @property
    def held(self):
        with self.transaction() as db:
            return db.execute("SELECT coalesce(sum(amount),0) FROM calls").fetchone()[0]

    def reserve(self, amount):
        if type(amount) is not int or amount <= 0:
            raise ValueError("Invalid reservation")
        ticket = uuid4().hex
        with self.transaction() as db:
            cap, paused = db.execute("SELECT cap, paused FROM account").fetchone()
            used = db.execute("SELECT coalesce(sum(amount),0) FROM calls").fetchone()[0]
            if paused or used + amount > cap:
                raise ValueError("Insufficient budget or paused account")
            db.execute("INSERT INTO calls VALUES (?,?,0)", (ticket, amount))
        return ticket

    def settle(self, ticket, charge):
        if type(charge) is not int or charge <= 0:
            raise ValueError("Unknown cost. Reservation retained.")
        with self.transaction() as db:
            row = db.execute(
                "SELECT amount FROM calls WHERE id=? AND settled=0", (ticket,)
            ).fetchone()
            if row is None:
                raise ValueError("Missing or settled ticket")
            over = charge > row[0]
            if over:
                db.execute("UPDATE account SET paused=1")
            db.execute("UPDATE calls SET amount=?,settled=1 WHERE id=?", (charge, ticket))
        if over:
            raise ValueError("Usage exceeded estimate. Account paused.")
