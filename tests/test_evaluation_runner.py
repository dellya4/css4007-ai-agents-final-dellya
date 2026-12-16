import pytest
from evaluation.evaluation_runner import extract_final_answer

from evaluation.evaluation_runner import (
    select_scenarios,
    extract_run_id,
    run_evaluation
)

from evaluation.scenario_loader import load_scenarios


def test_extract_run_id():

    output = """
    GNS3 data source: mock

    Run ID: feea029a-bbc1-4240-8ef1-b111d4629116

    Task status: COMPLETED
    """

    result = extract_run_id(output)

    assert result == (
        "feea029a-bbc1-4240-8ef1-b111d4629116"
    )


def test_extract_run_id_missing():

    assert extract_run_id(
        "No run identifier"
    ) is None


def test_select_mock_scenarios():

    scenarios = load_scenarios()

    selected = select_scenarios(
        scenarios,
        "mock"
    )

    ids = {
        item["id"]
        for item in selected
    }

    assert ids == {
        "E01",
        "E02",
        "E03",
        "E04",
        "E07"
    }


def test_select_real_scenarios():

    scenarios = load_scenarios()

    selected = select_scenarios(
        scenarios,
        "real"
    )

    ids = {
        item["id"]
        for item in selected
    }

    assert ids == {
        "E05",
        "E06",
        "E09",
        "E10"
    }


def test_unsafe_mock_scenario_excluded():

    scenarios = load_scenarios()

    selected = select_scenarios(
        scenarios,
        "mock"
    )

    ids = {
        item["id"]
        for item in selected
    }

    assert "E08" not in ids


def test_real_mode_requires_permission():

    with pytest.raises(PermissionError):
        run_evaluation(
            "real",
            allow_real=False
        )


def test_extract_final_answer():

    output = """
GNS3 data source: mock

You: Show all available GNS3 projects.

--- Agent step 1 ---
LLM selected: get_projects

--- Agent step 2 ---
Task status: COMPLETED

Agent: Available projects:
- Office-Reference
- Test-Lab
"""

    result = extract_final_answer(output)

    assert "Office-Reference" in result
    assert "Test-Lab" in result


def test_extract_final_answer_missing():

    output = """
Run ID: 123
Task status: FAILED
"""

    assert extract_final_answer(output) is None