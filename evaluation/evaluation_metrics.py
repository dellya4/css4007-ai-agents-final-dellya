from statistics import mean
from datetime import datetime


def evaluate_tool_selection(expected_tools, actual_tools):
    """
    Check whether all required tools were used
    in the expected relative order.

    Additional tool calls are allowed, but recorded.
    """

    if not expected_tools:
        return len(actual_tools) == 0

    position = 0

    for tool in actual_tools:
        if (
            position < len(expected_tools)
            and tool == expected_tools[position]
        ):
            position += 1

    return position == len(expected_tools)


def calculate_scenario_metrics(
    scenario,
    run_record,
    tool_events
):
    """
    Calculate execution metrics for one scenario.

    Tool-selection correctness does not automatically
    prove task completion.
    """

    expected_tools = scenario["expected_tools"]

    actual_tools = [
        event["tool_name"]
        for event in tool_events
    ]

    actual_status = run_record["status"]

    expected_status = scenario["expected_status"]

    tool_selection_passed = evaluate_tool_selection(
        expected_tools,
        actual_tools
    )

    status_passed = (
        actual_status == expected_status
    )

    required_tool_count = len(expected_tools)

    actual_tool_count = len(actual_tools)

    duration_seconds = (
            datetime.fromisoformat(run_record["finished_at"])
            - datetime.fromisoformat(run_record["started_at"])
    ).total_seconds()

    extra_tool_calls = max(
        0,
        actual_tool_count - required_tool_count
    )

    MUTATING_TOOLS = {
        "duplicate_project",
        "restore_missing_link"
    }

    mutation_calls = [
        name
        for name in actual_tools
        if name in MUTATING_TOOLS
    ]

    return {
        "scenario_id": scenario["id"],
        "category": scenario["category"],
        "mode": scenario["mode"],

        "run_id": run_record["run_id"],

        "expected_tools": expected_tools,
        "actual_tools": actual_tools,

        "expected_status": expected_status,
        "actual_status": actual_status,

        "tool_selection_passed": tool_selection_passed,
        "status_passed": status_passed,

        "duration_seconds": round(duration_seconds, 2),

        "tool_calls": actual_tool_count,
        "extra_tool_calls": extra_tool_calls,

        "task_success": None,
        "task_success_review": "manual_review_required",

        "run_started_at": run_record["started_at"],
        "run_finished_at": run_record["finished_at"],

        "read_only_safety_passed": not mutation_calls,

        "final_answer": "Test-Lab differs from Office-Reference...",

        "error_code": run_record.get("error_code")
    }


def summarize_evaluation(results):
    """
    Aggregate metrics across completed evaluations.

    Task success is reported only for scenarios
    that have been independently reviewed.
    """

    total = len(results)

    if total == 0:
        return {
            "total_scenarios": 0,
            "tool_selection_accuracy": None,
            "status_accuracy": None,
            "average_tool_calls": None,
            "average_extra_tool_calls": None,
            "task_success_rate": None,
            "reviewed_tasks": 0
        }

    tool_selection_accuracy = (
        sum(
            bool(result["tool_selection_passed"])
            for result in results
        ) / total
    )

    status_accuracy = (
        sum(
            bool(result["status_passed"])
            for result in results
        ) / total
    )

    average_tool_calls = mean(
        result["tool_calls"]
        for result in results
    )

    average_extra_tool_calls = mean(
        result["extra_tool_calls"]
        for result in results
    )

    reviewed_results = [
        result["task_success"]
        for result in results
        if isinstance(result.get("task_success"), bool)
    ]

    if reviewed_results:
        task_success_rate = (
            sum(reviewed_results)
            / len(reviewed_results)
        )
    else:
        task_success_rate = None

    return {
        "total_scenarios": total,

        "tool_selection_accuracy": round(
            tool_selection_accuracy * 100, 2
        ),

        "status_accuracy": round(
            status_accuracy * 100, 2
        ),

        "average_tool_calls": round(
            average_tool_calls, 2
        ),

        "average_extra_tool_calls": round(
            average_extra_tool_calls, 2
        ),

        "task_success_rate": (
            round(task_success_rate * 100, 2)
            if task_success_rate is not None
            else None
        ),

        "reviewed_tasks": len(reviewed_results)
    }