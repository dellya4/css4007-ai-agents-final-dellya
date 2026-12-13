import pytest

from evaluation.scenario_loader import (
    load_scenarios,
    validate_scenarios,
    get_scenario
)


def test_scenarios_load():

    scenarios = load_scenarios()

    assert len(scenarios) == 10


def test_scenarios_valid():

    scenarios = load_scenarios()

    assert validate_scenarios(scenarios) is True


def test_scenario_ids_unique():

    scenarios = load_scenarios()

    ids = [
        scenario["id"]
        for scenario in scenarios
    ]

    assert len(ids) == len(set(ids))


def test_get_existing_scenario():

    scenario = get_scenario("E01")

    assert scenario is not None
    assert scenario["id"] == "E01"


def test_unknown_scenario():

    scenario = get_scenario("UNKNOWN")

    assert scenario is None


def test_invalid_category():

    scenarios = load_scenarios()

    scenarios[0]["category"] = "invalid"

    with pytest.raises(ValueError):
        validate_scenarios(scenarios)


def test_duplicate_id():

    scenarios = load_scenarios()

    scenarios[1]["id"] = scenarios[0]["id"]

    with pytest.raises(ValueError):
        validate_scenarios(scenarios)


def test_required_fields():

    scenarios = load_scenarios()

    del scenarios[0]["request"]

    with pytest.raises(ValueError):
        validate_scenarios(scenarios)


def test_all_expected_tools_are_known():

    scenarios = load_scenarios()

    scenarios[0]["expected_tools"] = [
        "unknown_tool"
    ]

    with pytest.raises(ValueError):
        validate_scenarios(scenarios)