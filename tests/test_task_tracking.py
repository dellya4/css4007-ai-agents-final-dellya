from LLM.task_tracking import TaskTracker


def test_task_starts_running():

    tracker = TaskTracker()

    assert tracker.get_status() == "running"


def test_successful_task():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "match": True
    })

    tracker.complete()

    assert tracker.get_status() == "completed"


def test_failed_task():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "error": "PROJECT_NOT_FOUND"
    })

    tracker.complete()

    assert tracker.get_status() == "failed"

    assert (
        tracker.get_error_code()
        == "PROJECT_NOT_FOUND"
    )


def test_declined_repair():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "error": "REPAIR_DECLINED"
    })

    tracker.complete()

    assert tracker.get_status() == "cancelled"


def test_declined_clone():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "error": "CLONE_DECLINED"
    })

    tracker.complete()

    assert tracker.get_status() == "cancelled"


def test_cancelled_task_not_completed():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "error": "REPAIR_DECLINED"
    })

    tracker.complete()

    assert tracker.get_status() == "cancelled"


def test_agent_failure():

    tracker = TaskTracker()

    tracker.fail("AGENT_EXECUTION_FAILED")

    assert tracker.get_status() == "failed"


def test_tool_call_count():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "success": True
    })

    tracker.record_tool_result({
        "match": True
    })

    assert tracker.tool_calls == 2