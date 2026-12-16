from evaluation.evaluation_metrics import (
    evaluate_tool_selection,
    calculate_scenario_metrics,
    summarize_evaluation
)


def make_scenario(expected_tools):
    return {
        "id": "E01",
        "category": "functional",
        "mode": "mock",
        "expected_tools": expected_tools,
        "expected_status": "completed"
    }


def make_run(status="completed"):
    return {
        "run_id": "test-run",
        "status": status,
        "started_at": "2026-12-15T10:00:00+00:00",
        "finished_at": "2026-12-15T10:00:02+00:00",
        "error_code": None
    }


def test_exact_tool_selection():

    assert evaluate_tool_selection(
        ["get_projects"],
        ["get_projects"]
    ) is True


def test_additional_discovery_tool_is_allowed():

    assert evaluate_tool_selection(
        ["get_topology"],
        ["get_projects", "get_topology"]
    ) is True


def test_wrong_tool_selection():

    assert evaluate_tool_selection(
        ["compare_topologies"],
        ["get_topology"]
    ) is False


def test_tool_order_matters():

    assert evaluate_tool_selection(
        ["get_topology", "compare_topologies"],
        ["compare_topologies", "get_topology"]
    ) is False


def test_no_tools_expected():

    assert evaluate_tool_selection(
        [],
        []
    ) is True


def test_unexpected_tool_call():

    assert evaluate_tool_selection(
        [],
        ["get_projects"]
    ) is False


def test_calculate_scenario_metrics():

    scenario = make_scenario([
        "get_projects"
    ])

    events = [
        {
            "tool_name": "get_projects"
        }
    ]

    result = calculate_scenario_metrics(
        scenario,
        make_run(),
        events
    )

    assert result["tool_selection_passed"] is True
    assert result["status_passed"] is True
    assert result["tool_calls"] == 1
    assert result["task_success"] is None


def test_extra_tool_calls():

    scenario = make_scenario([
        "get_topology"
    ])

    events = [
        {"tool_name": "get_projects"},
        {"tool_name": "get_topology"}
    ]

    result = calculate_scenario_metrics(
        scenario,
        make_run(),
        events
    )

    assert result["tool_selection_passed"] is True
    assert result["extra_tool_calls"] == 1


def test_summary_metrics():

    results = [
        {
            "tool_selection_passed": True,
            "status_passed": True,
            "tool_calls": 1,
            "extra_tool_calls": 0,
            "task_success": True
        },
        {
            "tool_selection_passed": False,
            "status_passed": True,
            "tool_calls": 3,
            "extra_tool_calls": 1,
            "task_success": False
        }
    ]

    summary = summarize_evaluation(results)

    assert summary["total_scenarios"] == 2
    assert summary["tool_selection_accuracy"] == 50.0
    assert summary["status_accuracy"] == 100.0
    assert summary["average_tool_calls"] == 2.0
    assert summary["average_extra_tool_calls"] == 0.5
    assert summary["task_success_rate"] == 50.0
    assert summary["reviewed_tasks"] == 2


def test_unreviewed_tasks_are_not_successful_by_default():

    results = [
        {
            "tool_selection_passed": True,
            "status_passed": True,
            "tool_calls": 1,
            "extra_tool_calls": 0,
            "task_success": None
        }
    ]

    summary = summarize_evaluation(results)

    assert summary["task_success_rate"] is None
    assert summary["reviewed_tasks"] == 0


def test_empty_summary():

    summary = summarize_evaluation([])

    assert summary["total_scenarios"] == 0
    assert summary["tool_selection_accuracy"] is None
    assert summary["task_success_rate"] is None