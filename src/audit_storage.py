
import sqlite3
import json

from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone


DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "advanced_audits.db"
)


class AuditStorage:

    def __init__(self, db_path=DB_PATH):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    def connect(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize(self):

        with closing(self.connect()) as connection:

            connection.execute(
                "PRAGMA journal_mode=WAL"
            )

            connection.execute("""
                CREATE TABLE IF NOT EXISTS advanced_audits (
                    call_id TEXT PRIMARY KEY,
                    audit_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    risk_score INTEGER,
                    violation_count INTEGER NOT NULL,
                    semantic_alert_count INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    result_json TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_audit_date
                ON advanced_audits(created_at)
            """)

            connection.commit()

    def save(self, result, audit_type):

        if audit_type not in (
            "audio", "semantic", "conversation"
        ):
            raise ValueError("Invalid audit type.")

        if not result.get("call_id"):
            raise ValueError("Call ID is required.")

        violations = result.get("violations", [])

        alerts = result.get("semantic_alerts", [])

        # Store metadata, not private transcripts
        sanitized = {
            "call_id": result["call_id"],
            "status": result["status"],
            "risk_score": result.get("risk_score"),
            "semantic_status": result.get("semantic_status"),
            "violations": [
                {
                    "policy_id": v["policy_id"],
                    "severity": v["severity"],
                    "message_index": v.get("message_index"),
                    "start": v.get("start"),
                    "end": v.get("end")
                }
                for v in violations
            ],
            "semantic_alerts": [
                {
                    "policy_id": a["policy_id"],
                    "similarity": a.get("similarity")
                }
                for a in alerts
            ]
        }

        with closing(self.connect()) as connection:

            connection.execute("""
                INSERT INTO advanced_audits (
                    call_id,
                    audit_type,
                    status,
                    risk_score,
                    violation_count,
                    semantic_alert_count,
                    created_at,
                    result_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(call_id) DO NOTHING
            """, (
                result["call_id"],
                audit_type,
                result["status"],
                result.get("risk_score"),
                len(violations),
                len(alerts),
                datetime.now(timezone.utc).isoformat(),
                json.dumps(
                    sanitized,
                    default=lambda value: value.value
                )
            ))

            connection.commit()

    def history(self, limit=50):

        limit = max(1, min(int(limit), 500))

        with closing(self.connect()) as connection:

            rows = connection.execute("""
                SELECT
                    call_id,
                    audit_type,
                    status,
                    risk_score,
                    violation_count,
                    semantic_alert_count,
                    created_at
                FROM advanced_audits
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [dict(row) for row in rows]

    def summary(self):

        with closing(self.connect()) as connection:

            row = connection.execute("""
                SELECT
                    COUNT(*) AS total_audits,

                    COALESCE(SUM(
                        CASE WHEN status = 'SAFE'
                        THEN 1 ELSE 0 END
                    ), 0) AS safe_calls,

                    COALESCE(SUM(
                        CASE WHEN status = 'CRITICAL'
                        THEN 1 ELSE 0 END
                    ), 0) AS critical_calls,

                    COALESCE(SUM(
                        CASE WHEN status = 'REVIEW'
                        THEN 1 ELSE 0 END
                    ), 0) AS review_calls,

                    COALESCE(SUM(
                        CASE WHEN status = 'VIOLATION'
                        THEN 1 ELSE 0 END
                    ), 0) AS violation_calls

                FROM advanced_audits
            """).fetchone()

            return dict(row)
