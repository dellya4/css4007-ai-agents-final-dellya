import pytest

from LLM.execution_logger import ExecutionLogger

from LLM.report_generator import (
    generate_report,
    calculate_duration
)


def test_duration_calculation():

    duration = calculate_duration(
        "2026-12-12T10:00:00+00:00",
        "2026-12-12T10:00:05+00:00"
    )

    assert duration == 5.0


def test_generate_completed_report(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("mock")

    logger.log_tool(
        run_id,
        1,
        "get_projects",
        {},
        10
    )

    logger.finish_run(
        run_id,
        status="completed"
    )

    report = generate_report(
        run_id,
        logger
    )

    assert "# Agent Execution Report" in report
    assert "COMPLETED" in report
    assert "get_projects" in report


def test_generate_failed_report(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("real")

    logger.log_tool(
        run_id,
        1,
        "restore_missing_link",
        {
            "error": "PROJECT_NOT_FOUND"
        },
        5
    )

    logger.finish_run(
        run_id,
        status="failed",
        error_code="PROJECT_NOT_FOUND"
    )

    report = generate_report(
        run_id,
        logger
    )

    assert "FAILED" in report
    assert "PROJECT_NOT_FOUND" in report


def test_generate_cancelled_report(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    run_id = logger.start_run("real")

    logger.finish_run(
        run_id,
        status="cancelled",
        error_code="REPAIR_DECLINED"
    )

    report = generate_report(
        run_id,
        logger
    )

    assert "CANCELLED" in report
    assert "REPAIR_DECLINED" in report


def test_unknown_run_rejected(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    with pytest.raises(ValueError):

        generate_report(
            "unknown-run",
            logger
        )


def test_recent_runs(tmp_path):

    logger = ExecutionLogger(
        tmp_path / "test.db"
    )

    logger.start_run("mock")
    logger.start_run("real")

    runs = logger.get_recent_runs(10)

    assert len(runs) == 2