import json
import sqlite3

from LLM.execution_logger import ExecutionLogger


def test_logger_creates_database(tmp_path):

    db_path = tmp_path / "agent_logs.db"

    ExecutionLogger(db_path)

    assert db_path.exists()


def test_start_run(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("mock")

    run = logger.get_run(run_id)

    assert run["run_id"] == run_id
    assert run["mode"] == "mock"
    assert run["status"] == "running"


def test_finish_run(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("real")

    logger.finish_run(
        run_id,
        status="completed"
    )

    run = logger.get_run(run_id)

    assert run["status"] == "completed"
    assert run["finished_at"] is not None


def test_tool_logging(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("mock")

    logger.log_tool(
        run_id=run_id,
        step=1,
        tool_name="get_projects",
        result={
            "projects": [
                {"name": "Office-Reference"}
            ]
        },
        duration_ms=12.5
    )

    events = logger.get_tool_events(run_id)

    assert len(events) == 1
    assert events[0]["tool_name"] == "get_projects"
    assert events[0]["status"] == "success"


def test_failed_tool_logged(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("real")

    logger.log_tool(
        run_id=run_id,
        step=2,
        tool_name="restore_missing_link",
        result={
            "error": "REPAIR_DECLINED"
        },
        duration_ms=20
    )

    events = logger.get_tool_events(run_id)

    summary = json.loads(
        events[0]["result_summary"]
    )

    assert events[0]["status"] == "error"
    assert summary["error_code"] == "REPAIR_DECLINED"


def test_tool_count_updated(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("mock")

    for step in range(1, 4):
        logger.log_tool(
            run_id,
            step,
            "get_projects",
            {},
            5.0
        )

    run = logger.get_run(run_id)

    assert run["tool_calls"] == 3


def test_sensitive_result_not_stored(tmp_path):

    db_path = tmp_path / "test.db"

    logger = ExecutionLogger(db_path)

    run_id = logger.start_run("real")

    logger.log_tool(
        run_id,
        1,
        "get_projects",
        {
            "api_key": "SECRET_API_KEY_123",
            "password": "SECRET_PASSWORD_123",
            "match": True
        },
        10
    )

    events = logger.get_tool_events(run_id)

    summary = events[0]["result_summary"]

    assert "SECRET_API_KEY_123" not in summary
    assert "SECRET_PASSWORD_123" not in summary

    # Verify that secrets are absent from persisted
    # SQLite text fields as well.
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute(
            "SELECT result_summary FROM tool_events"
        ).fetchall()

    stored = str(rows)

    assert "SECRET_API_KEY_123" not in stored
    assert "SECRET_PASSWORD_123" not in stored