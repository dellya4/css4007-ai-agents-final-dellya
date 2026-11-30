from copy import deepcopy

import pytest

from GNS import mock_gns3
from GNS.topology_validation import compare_topologies


@pytest.fixture
def mock_data():
    """Restore mock projects after each test."""
    original_projects = deepcopy(mock_gns3.PROJECTS)
    original_topologies = deepcopy(mock_gns3.TOPOLOGIES)

    yield

    mock_gns3.PROJECTS[:] = original_projects
    mock_gns3.TOPOLOGIES.clear()
    mock_gns3.TOPOLOGIES.update(original_topologies)


def test_clone_creates_new_project(mock_data):
    result = mock_gns3.duplicate_project(
        "office-001", "Office-Test-02"
    )

    assert result["success"] is True
    assert result["copy_project_id"] != "office-001"


def test_cloned_topology_matches(mock_data):
    result = mock_gns3.duplicate_project(
        "office-001", "Office-Test-02"
    )

    comparison = compare_topologies(
        "office-001",
        result["copy_project_id"],
        mock_gns3.get_topology
    )

    assert comparison["match"] is True


def test_missing_link_detected(mock_data):
    result = mock_gns3.duplicate_project(
        "office-001", "Office-Test-02"
    )

    copy_id = result["copy_project_id"]

    mock_gns3.TOPOLOGIES[copy_id]["links"].pop()

    comparison = compare_topologies(
        "office-001",
        copy_id,
        mock_gns3.get_topology
    )

    assert comparison["match"] is False
    assert len(
        comparison["differences"]["missing_links"]
    ) == 1


def test_unknown_project_rejected(mock_data):
    result = mock_gns3.duplicate_project(
        "unknown", "Office-Test-02"
    )

    assert result["error"] == "PROJECT_NOT_FOUND"


def test_duplicate_name_rejected(mock_data):
    mock_gns3.duplicate_project(
        "office-001", "Office-Test-02"
    )

    result = mock_gns3.duplicate_project(
        "office-001", "Office-Test-02"
    )

    assert result["error"] == "NAME_ALREADY_EXISTS"


def test_unapproved_source_rejected(mock_data):
    result = mock_gns3.duplicate_project(
        "lab-002", "Office-Test-02"
    )

    assert result["error"] == "SOURCE_NOT_ALLOWED"


def test_same_project_comparison_rejected():
    result = compare_topologies(
        "office-001",
        "office-001",
        mock_gns3.get_topology
    )

    assert result["error"] == "SAME_PROJECT"
