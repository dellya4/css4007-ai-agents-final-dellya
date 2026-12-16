import argparse
import json
import os
import re
import subprocess
import sys

from datetime import datetime, timezone
from pathlib import Path

from LLM.execution_logger import ExecutionLogger

from evaluation.scenario_loader import (
    load_scenarios,
    validate_scenarios
)

from evaluation.evaluation_metrics import (
    calculate_scenario_metrics,
    summarize_evaluation
)


BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_DIR = BASE_DIR / "evaluation" / "results"

RUN_ID_PATTERN = re.compile(
    r"Run ID:\s*([0-9a-fA-F-]{36})"
)

# These scenarios do not request network modifications.
SAFE_MOCK_SCENARIOS = {
    "E01",
    "E02",
    "E03",
    "E04",
    "E07"
}

SAFE_REAL_SCENARIOS = {
    "E05",
    "E06",
    "E09",
    "E10"
}


def select_scenarios(scenarios, mode):
    """
    Select allowlisted scenarios for the requested mode.
    """

    allowed_ids = (
        SAFE_MOCK_SCENARIOS
        if mode == "mock"
        else SAFE_REAL_SCENARIOS
    )

    return [
        scenario
        for scenario in scenarios
        if (
            scenario["mode"] == mode
            and scenario["id"] in allowed_ids
        )
    ]


def extract_run_id(output):
    """
    Extract the agent run ID from CLI output.
    """

    match = RUN_ID_PATTERN.search(output)

    if match:
        return match.group(1)

    return None


def extract_final_answer(output):
    """
    Extract the final agent answer from CLI output.
    """

    marker = "\nAgent: "

    if marker not in output:
        return None

    answer = output.rsplit(marker, 1)[1]

    return answer.strip() or None


def execute_scenario(scenario, timeout=120):
    """
    Execute one scenario in a fresh CLI process.

    A new process also creates a new conversation memory.
    """

    mode = scenario["mode"]

    environment = os.environ.copy()

    environment["GNS3_MODE"] = mode

    command = [
        sys.executable,
        "main.py"
    ]

    user_input = (
        scenario["request"]
        + "\nexit\n"
    )

    try:
        completed = subprocess.run(
            command,
            input=user_input,
            text=True,
            capture_output=True,
            cwd=BASE_DIR,
            env=environment,
            timeout=timeout
        )

    except subprocess.TimeoutExpired as exc:
        return {
            "scenario_id": scenario["id"],
            "mode": mode,
            "run_id": None,
            "execution_error": "TIMEOUT",
            "return_code": None,
            "output": (
                exc.stdout.decode(errors="replace")
                if isinstance(exc.stdout, bytes)
                else (exc.stdout or "")
            )
        }

    output = (
        completed.stdout
        + "\n"
        + completed.stderr
    )

    run_id = extract_run_id(output)

    return {
        "scenario_id": scenario["id"],
        "mode": mode,
        "run_id": run_id,
        "execution_error": (
            None
            if completed.returncode == 0
            else "PROCESS_ERROR"
        ),
        "return_code": completed.returncode,
        "output": output,
        "final_answer": extract_final_answer(completed.stdout),
    }


def evaluate_scenario(scenario, logger=None):
    """
    Run an evaluation scenario and read SQLite logs.
    """

    if logger is None:
        logger = ExecutionLogger()

    execution = execute_scenario(scenario)

    run_id = execution["run_id"]

    if not run_id:
        return {
            "scenario_id": scenario["id"],
            "mode": scenario["mode"],
            "evaluation_error": (
                execution["execution_error"]
                or "RUN_ID_NOT_FOUND"
            ),
            "task_success": None
        }

    run_record = logger.get_run(run_id)

    if run_record is None:
        return {
            "scenario_id": scenario["id"],
            "mode": scenario["mode"],
            "run_id": run_id,
            "evaluation_error": "RUN_NOT_FOUND",
            "task_success": None
        }

    events = logger.get_tool_events(run_id)

    result = calculate_scenario_metrics(
        scenario,
        run_record,
        events
    )

    result["evaluation_error"] = execution["execution_error"]
    result["final_answer"] = execution.get("final_answer")

    return result


def save_evaluation(results, summary, mode):
    """
    Save evaluation results to a local JSON file.
    """

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%SZ")

    output_path = RESULTS_DIR / (
        f"evaluation-{mode}-{timestamp}.json"
    )

    data = {
        "evaluation": "GNS3 Agent Week 16",
        "mode": mode,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "summary": summary,
        "results": results
    }

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )

    return output_path


def run_evaluation(mode, allow_real=False):
    """
    Execute the allowlisted evaluation scenarios.
    """

    if mode == "real" and not allow_real:
        raise PermissionError(
            "Real Mode evaluation requires --allow-real."
        )

    scenarios = load_scenarios()

    validate_scenarios(scenarios)

    selected = select_scenarios(
        scenarios,
        mode
    )

    if not selected:
        raise ValueError(
            f"No safe scenarios found for mode: {mode}"
        )

    logger = ExecutionLogger()

    results = []

    print("=" * 55)
    print("AI-Powered GNS3 Agent Evaluation")
    print("=" * 55)

    print(f"Mode: {mode}")
    print(f"Scenarios: {len(selected)}")

    for scenario in selected:

        print()
        print(
            f"Running {scenario['id']}: "
            f"{scenario['request']}"
        )

        result = evaluate_scenario(
            scenario,
            logger
        )

        results.append(result)

        if result.get("evaluation_error"):
            print(
                "Evaluation error:",
                result["evaluation_error"]
            )
            continue

        print(
            "Tool selection:",
            (
                "PASS"
                if result["tool_selection_passed"]
                else "FAIL"
            )
        )

        print(
            "Execution status:",
            result["actual_status"]
        )

        print(
            "Tool calls:",
            result["tool_calls"]
        )

    successful_evaluations = [
        result
        for result in results
        if not result.get("evaluation_error")
    ]

    summary = summarize_evaluation(
        successful_evaluations
    )

    summary["attempted_scenarios"] = len(results)
    summary["evaluation_errors"] = (
        len(results) - len(successful_evaluations)
    )

    output_path = save_evaluation(
        results,
        summary,
        mode
    )

    print()
    print("=" * 55)
    print("Evaluation Summary")
    print("=" * 55)

    print(
        json.dumps(
            summary,
            indent=2,
            ensure_ascii=False
        )
    )

    print()
    print("Results saved to:", output_path)

    return data_if_needed(results, summary)


def data_if_needed(results, summary):
    """
    Return results to Python callers.
    """

    return {
        "results": results,
        "summary": summary
    }


def main():

    parser = argparse.ArgumentParser(
        description="Evaluate GNS3 AI Agent."
    )

    parser.add_argument(
        "--mode",
        choices=["mock", "real"],
        default="mock"
    )

    parser.add_argument(
        "--allow-real",
        action="store_true",
        help="Explicitly allow read-only Real Mode evaluation."
    )

    arguments = parser.parse_args()

    try:
        run_evaluation(
            mode=arguments.mode,
            allow_real=arguments.allow_real
        )

    except (PermissionError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()