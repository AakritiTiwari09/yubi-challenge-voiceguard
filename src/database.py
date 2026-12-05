
import sqlite3
from pathlib import Path
from contextlib import contextmanager


class AuditDatabase:

    def __init__(self, db_path="reports/voiceguard.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    @contextmanager
    def connect(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=30
        )

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 30000")

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def initialize(self):

        with self.connect() as conn:

            conn.execute("PRAGMA journal_mode = WAL")

            conn.executescript("""
                CREATE TABLE IF NOT EXISTS audits (
                    call_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL CHECK (
                        status IN (
                            'SAFE', 'REVIEW',
                            'VIOLATION', 'CRITICAL'
                        )
                    ),
                    risk_score INTEGER NOT NULL
                        CHECK (risk_score BETWEEN 0 AND 100),
                    audited_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS violations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_id TEXT NOT NULL,
                    policy_id TEXT NOT NULL,
                    description TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message_index INTEGER NOT NULL,
                    evidence TEXT,
                    FOREIGN KEY (call_id)
                        REFERENCES audits(call_id)
                        ON DELETE CASCADE,
                    UNIQUE (
                        call_id,
                        policy_id,
                        message_index
                    )
                );

                CREATE INDEX IF NOT EXISTS idx_status
                ON audits(status);

                CREATE INDEX IF NOT EXISTS idx_policy
                ON violations(policy_id);
            """)

    def save_result(self, result):

        self.save_batch([result])

    def save_batch(self, results):

        with self.connect() as conn:

            for result in results:

                conn.execute("""
                    INSERT INTO audits (
                        call_id, status, risk_score
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(call_id) DO UPDATE SET
                        status = excluded.status,
                        risk_score = excluded.risk_score,
                        audited_at = CURRENT_TIMESTAMP
                """, (
                    result.call_id,
                    result.status,
                    result.risk_score
                ))

                conn.execute(
                    "DELETE FROM violations WHERE call_id = ?",
                    (result.call_id,)
                )

                conn.executemany("""
                    INSERT INTO violations (
                        call_id,
                        policy_id,
                        description,
                        severity,
                        message_index,
                        evidence
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, [
                    (
                        result.call_id,
                        v.policy_id,
                        v.description,
                        v.severity.value,
                        v.message_index,
                        v.evidence
                    )
                    for v in result.violations
                ])

    def get_summary(self):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT status, COUNT(*) AS count
                FROM audits
                GROUP BY status
            """).fetchall()

            summary = {
                "SAFE": 0,
                "REVIEW": 0,
                "VIOLATION": 0,
                "CRITICAL": 0
            }

            for row in rows:
                summary[row["status"]] = row["count"]

            summary["total"] = sum(summary.values())

            return summary

    def get_recent_violations(self, limit=20):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT
                    v.call_id,
                    v.policy_id,
                    v.description,
                    v.severity,
                    v.message_index,
                    a.risk_score,
                    a.audited_at
                FROM violations v
                JOIN audits a
                    ON v.call_id = a.call_id
                ORDER BY v.id DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [dict(row) for row in rows]

    def get_policy_distribution(self):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT
                    policy_id,
                    description,
                    COUNT(*) AS count
                FROM violations
                GROUP BY policy_id, description
                ORDER BY count DESC
            """).fetchall()

            return [dict(row) for row in rows]
