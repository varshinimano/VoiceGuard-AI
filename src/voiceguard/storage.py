import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager

SCHEMA = '''
CREATE TABLE IF NOT EXISTS calls (
    call_id TEXT PRIMARY KEY,
    customer_id TEXT,
    agent_id TEXT NOT NULL,
    transcript TEXT NOT NULL,
    status TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_level TEXT NOT NULL,
    safety_score INTEGER NOT NULL,
    findings_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_calls_created_at ON calls(created_at);
CREATE INDEX IF NOT EXISTS idx_calls_risk_level ON calls(risk_level);
'''

class DuplicateCallError(Exception):
    pass

class Repository:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path, timeout=15)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA busy_timeout=15000")
            conn.execute("PRAGMA foreign_keys=ON")

            with conn:
                yield conn

        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(SCHEMA)

    def insert_call(self, record: dict):
        try:
            with self.connect() as conn:
                conn.execute(
                    '''INSERT INTO calls
                    (call_id, customer_id, agent_id, transcript, status, risk_score,
                     risk_level, safety_score, findings_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    (record["call_id"], record.get("customer_id"), record["agent_id"],
                     record["transcript"], record["status"], record["risk_score"],
                     record["risk_level"], record["safety_score"],
                     json.dumps(record["findings"])),
                )
        except sqlite3.IntegrityError as exc:
            if "calls.call_id" in str(exc) or "UNIQUE constraint failed" in str(exc):
                raise DuplicateCallError(record["call_id"]) from exc
            raise

    def get_call(self, call_id: str):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM calls WHERE call_id=?", (call_id,)).fetchone()
        return self._decode(row) if row else None

    def list_calls(self, limit: int = 100):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM calls ORDER BY created_at DESC, call_id DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return [self._decode(r) for r in rows]

    def stats(self):
        with self.connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
            flagged = conn.execute("SELECT COUNT(*) FROM calls WHERE risk_score > 0").fetchone()[0]
            critical = conn.execute("SELECT COUNT(*) FROM calls WHERE risk_level='critical'").fetchone()[0]
            avg = conn.execute("SELECT COALESCE(AVG(safety_score), 100) FROM calls").fetchone()[0]
        return {"total_calls": total, "flagged_calls": flagged,
                "critical_calls": critical, "average_safety_score": round(avg, 2)}

    @staticmethod
    def _decode(row):
        result = dict(row)
        result["findings"] = json.loads(result.pop("findings_json"))
        return result
