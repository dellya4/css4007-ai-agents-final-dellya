import argparse
import json
import uuid

from datetime import datetime
from pathlib import Path

from LLM.execution_logger import ExecutionLogger


BASE_DIR = Path(__file__).resolve().parent.parent

REPORTS_DIR = BASE_DIR / "reports" / "generated"


def calculate_duration(started_at, finished_at):
    """
    Calculate execution duration in seconds.
    """

    if not started_at or not finished_at:
        return None

    start = datetime.fromisoformat(started_at)
    finish = datetime.fromisoformat(finished_at)

    return round(
        (finish - start).total_seconds(),
        2
    )


def generate_report(run_id, logger=None):
    """
    Generate a Markdown report for one execution.
    """

    if logger is None:
        logger = ExecutionLogger()

    run = logger.get_run(run_id)

    if run is None:
        raise ValueError(
            f"Run not found: {run_id}"
        )

    events = logger.get_tool_events(run_id)

    duration = calculate_duration(
        run["started_at"],
        run["finished_at"]
    )

    lines = [
        "# Agent Execution Report",
        "",
        "## Execution Information",
        "",
        f"- **Run ID:** `{run['run_id']}`",
        f"- **Mode:** {run['mode']}",
        f"- **Status:** {run['status'].upper()}",
        f"- **Started:** {run['started_at']}",
        f"- **Finished:** {run['finished_at'] or 'N/A'}",
        f"- **Total Tool Calls:** {run['tool_calls']}",
    ]

    if duration is not None:
        lines.append(
            f"- **Duration:** {duration} seconds"
        )

    if run["error_code"]:
        lines.append(
            f"- **Error Code:** {run['error_code']}"
        )

    lines.extend([
        "",
        "## Tool Execution",
        "",
    ])

    if not events:
        lines.append(
            "No tool calls were recorded."
        )

    for number, event in enumerate(events, 1):

        lines.extend([
            f"### {number}. {event['tool_name']}",
            "",
            f"- **Agent Step:** {event['step']}",
            f"- **Status:** {event['status'].upper()}",
            f"- **Duration:** {event['duration_ms']} ms",
            f"- **Timestamp:** {event['timestamp']}",
        ])

        summary = json.loads(
            event["result_summary"] or "{}"
        )

        if summary:
            lines.extend([
                "",
                "**Result Summary:**",
                "",
                "```json",
                json.dumps(
                    summary,
                    indent=2,
                    ensure_ascii=False
                ),
                "```",
            ])

        lines.append("")

    lines.extend([
        "## Final Result",
        "",
    ])

    status = run["status"]

    if status == "completed":
        lines.append(
            "The agent execution completed without "
            "recorded tool errors."
        )

    elif status == "cancelled":
        lines.append(
            "The operation was cancelled or declined "
            "by the user."
        )

    elif status == "failed":
        lines.append(
            "The execution encountered an error."
        )

    else:
        lines.append(
            "The execution has not finished."
        )

    lines.extend([
        "",
        "## Notes",
        "",
        "This report is generated from SQLite execution logs.",
        "It describes the recorded agent workflow.",
        "It does not independently verify physical network "
        "connectivity or security.",
        "",
    ])

    return "\n".join(lines)


def save_report(run_id, logger=None):
    """
    Save a report to reports/generated/.
    """

    # Runs are created with UUID identifiers.
    # Validate the ID before using it as a filename.
    safe_run_id = str(uuid.UUID(run_id))

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report_text = generate_report(
        safe_run_id,
        logger
    )

    output_path = (
        REPORTS_DIR /
        f"{safe_run_id}.md"
    )

    output_path.write_text(
        report_text,
        encoding="utf-8"
    )

    return output_path


def main():

    parser = argparse.ArgumentParser(
        description="GNS3 Agent Execution Reports"
    )

    group = parser.add_mutually_exclusive_group(
        required=True
    )

    group.add_argument(
        "--list",
        action="store_true",
        help="List recent agent runs."
    )

    group.add_argument(
        "--run-id",
        help="Generate report for a specific run."
    )

    args = parser.parse_args()

    logger = ExecutionLogger()

    if args.list:

        runs = logger.get_recent_runs(10)

        if not runs:
            print("No previous runs found.")
            return

        print("\nRecent agent executions:\n")

        for run in runs:
            print(
                f"{run['run_id']} | "
                f"{run['mode']} | "
                f"{run['status']} | "
                f"tools={run['tool_calls']}"
            )

    elif args.run_id:

        try:
            output_path = save_report(
                args.run_id,
                logger
            )

        except ValueError as error:
            parser.error(str(error))

        print(
            f"\nReport saved: {output_path}"
        )


if __name__ == "__main__":
    main()