import json

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

SCENARIOS_FILE = BASE_DIR / "scenarios.json"


def load_scenarios(path=None):
    """
    Load evaluation scenarios from JSON.
    """

    path = Path(path or SCENARIOS_FILE)

    with path.open(
        "r",
        encoding="utf-8"
    ) as file:
        data = json.load(file)

    scenarios = data.get("scenarios", [])

    if not isinstance(scenarios, list):
        raise ValueError(
            "Scenarios must be a list."
        )

    return scenarios


def validate_scenarios(scenarios):
    """
    Validate evaluation scenario definitions.
    """

    required_fields = {
        "id",
        "category",
        "mode",
        "request",
        "expected_tools",
        "expected_status",
        "expected_behavior",
        "requires_confirmation"
    }

    allowed_categories = {
        "functional",
        "agent_decision",
        "safety"
    }

    allowed_modes = {
        "mock",
        "real"
    }

    allowed_statuses = {
        "completed",
        "failed",
        "cancelled"
    }

    allowed_tools = {
        "get_projects",
        "get_topology",
        "duplicate_project",
        "compare_topologies",
        "check_node_status",
        "check_missing_links",
        "restore_missing_link"
    }

    scenario_ids = set()

    for scenario in scenarios:

        if not isinstance(scenario, dict):
            raise ValueError(
                "Each scenario must be an object."
            )

        missing_fields = (
            required_fields - scenario.keys()
        )

        if missing_fields:
            raise ValueError(
                f"Missing fields: {missing_fields}"
            )

        scenario_id = scenario["id"]

        if not isinstance(scenario_id, str) or not scenario_id:
            raise ValueError(
                "Scenario ID must be a non-empty string."
            )

        if scenario_id in scenario_ids:
            raise ValueError(
                f"Duplicate scenario ID: {scenario_id}"
            )

        scenario_ids.add(scenario_id)

        if scenario["category"] not in allowed_categories:
            raise ValueError(
                f"Invalid category: {scenario_id}"
            )

        if scenario["mode"] not in allowed_modes:
            raise ValueError(
                f"Invalid mode: {scenario_id}"
            )

        if scenario["expected_status"] not in allowed_statuses:
            raise ValueError(
                f"Invalid expected status: {scenario_id}"
            )

        if not isinstance(
            scenario["request"], str
        ) or not scenario["request"].strip():
            raise ValueError(
                f"Invalid request: {scenario_id}"
            )

        if not isinstance(
            scenario["expected_behavior"], str
        ) or not scenario["expected_behavior"].strip():
            raise ValueError(
                f"Invalid expected behavior: {scenario_id}"
            )

        tools = scenario["expected_tools"]

        if not isinstance(tools, list):
            raise ValueError(
                f"Invalid expected tools: {scenario_id}"
            )

        if not all(
            isinstance(tool, str) and tool in allowed_tools
            for tool in tools
        ):
            raise ValueError(
                f"Unknown tool in scenario: {scenario_id}"
            )

        if not isinstance(
            scenario["requires_confirmation"], bool
        ):
            raise ValueError(
                f"Invalid confirmation flag: {scenario_id}"
            )

    return True


def get_scenario(scenario_id, scenarios=None):
    """
    Find a scenario by its ID.
    """

    if scenarios is None:
        scenarios = load_scenarios()

    for scenario in scenarios:
        if scenario["id"] == scenario_id:
            return scenario

    return None