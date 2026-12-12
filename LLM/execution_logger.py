import json
import sqlite3
import uuid

from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "agent_logs.db"


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class ExecutionLogger:
    """
    Stores agent execution metadata in SQLite.

    Sensitive API credentials and full tool responses
    are not stored.
    """

    def __init__(self, db_path=None):
        self.db_path = Path(db_path or DEFAULT_DB_PATH)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

    def _connect(self):
        connection = sqlite3.connect(
            str(self.db_path),
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        return connection

    def _initialize_database(self):
        with self._connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    finished_at TEXT,
                    tool_calls INTEGER DEFAULT 0,
                    error_code TEXT
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS tool_events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    step INTEGER NOT NULL,
                    tool_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    duration_ms REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    result_summary TEXT,
                    FOREIGN KEY (run_id) REFERENCES runs(run_id)
                )
            """)

    def start_run(self, mode):
        run_id = str(uuid.uuid4())

        with self._connect() as connection:
            connection.execute("""
                INSERT INTO runs (
                    run_id,
                    mode,
                    status,
                    started_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                run_id,
                mode,
                "running",
                utc_now()
            ))

        return run_id

    def log_tool(
        self,
        run_id,
        step,
        tool_name,
        result,
        duration_ms
    ):
        """
        Store only safe structured metadata.
        """

        error_code = result.get("error")

        status = (
            "error"
            if error_code
            else "success"
        )

        summary = {}

        # Explicit allowlist of non-secret result fields.
        for key in (
            "success",
            "match",
            "repair_needed",
            "missing_links_count",
            "total_nodes",
            "source_node_count",
            "copy_node_count",
            "source_link_count",
            "copy_link_count",
        ):
            value = result.get(key)

            if isinstance(value, (bool, int, float)):
                summary[key] = value

        if error_code:
            summary["error_code"] = str(error_code)[:100]

        with self._connect() as connection:

            connection.execute("""
                INSERT INTO tool_events (
                    run_id,
                    step,
                    tool_name,
                    status,
                    duration_ms,
                    timestamp,
                    result_summary
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                step,
                tool_name,
                status,
                round(duration_ms, 2),
                utc_now(),
                json.dumps(summary)
            ))

            connection.execute("""
                UPDATE runs
                SET tool_calls = tool_calls + 1
                WHERE run_id = ?
            """, (run_id,))

    def finish_run(
        self,
        run_id,
        status="completed",
        error_code=None
    ):
        with self._connect() as connection:

            connection.execute("""
                UPDATE runs
                SET
                    status = ?,
                    finished_at = ?,
                    error_code = ?
                WHERE run_id = ?
            """, (
                status,
                utc_now(),
                error_code,
                run_id
            ))

    def get_run(self, run_id):
        with self._connect() as connection:

            row = connection.execute("""
                SELECT *
                FROM runs
                WHERE run_id = ?
            """, (run_id,)).fetchone()

        return dict(row) if row else None

    def get_tool_events(self, run_id):
        with self._connect() as connection:

            rows = connection.execute("""
                SELECT *
                FROM tool_events
                WHERE run_id = ?
                ORDER BY event_id
            """, (run_id,)).fetchall()

        return [dict(row) for row in rows]


    def get_recent_runs(self, limit=10):
        """
        Return recent agent executions from SQLite.
        """

        limit = int(limit)

        if limit < 1:
            raise ValueError(
                "Limit must be greater than zero."
            )

        with self._connect() as connection:
            rows = connection.execute("""
                SELECT *
                FROM runs
                ORDER BY started_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]