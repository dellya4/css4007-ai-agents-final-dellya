from copy import deepcopy

import pytest

from LLM import agent
from GNS import mock_gns3


@pytest.fixture
def experimental_copy():
    """Create and restore an isolated mock test fixture."""
    projects_before = deepcopy(mock_gns3.PROJECTS)
    topologies_before = deepcopy(mock_gns3.TOPOLOGIES)
    approved_before = set(mock_gns3.APPROVED_COPIES)

    result = mock_gns3.duplicate_project(
        "office-001",
        "Office-Recovery-Test"
    )

    assert result["success"] is True

    copy_id = result["copy_project_id"]

    yield copy_id

    mock_gns3.PROJECTS[:] = projects_before
    mock_gns3.TOPOLOGIES.clear()
    mock_gns3.TOPOLOGIES.update(topologies_before)
    mock_gns3.APPROVED_COPIES.clear()
    mock_gns3.APPROVED_COPIES.update(approved_before)


def damage_copy(copy_id):
    mock_gns3.TOPOLOGIES[copy_id]["links"].pop()


def test_restore_one_missing_link(experimental_copy):
    copy_id = experimental_copy
    damage_copy(copy_id)

    result = mock_gns3.restore_missing_link(
        "office-001", copy_id
    )

    assert result["success"] is True
    assert result["verification"]["match"] is True


def test_reference_cannot_be_repaired():
    result = mock_gns3.restore_missing_link(
        "office-001", "office-001"
    )

    assert result["error"] == "SAME_PROJECT"


def test_unapproved_project_rejected(experimental_copy):
    result = mock_gns3.restore_missing_link(
        "office-001", "lab-002"
    )

    assert result["error"] == "RECOVERY_NOT_ALLOWED"


def test_no_unnecessary_repair(experimental_copy):
    result = mock_gns3.restore_missing_link(
        "office-001", experimental_copy
    )

    assert result["error"] == "UNSUPPORTED_RECOVERY"


def test_reference_unchanged(experimental_copy):
    reference_before = deepcopy(
        mock_gns3.TOPOLOGIES["office-001"]
    )

    damage_copy(experimental_copy)

    mock_gns3.restore_missing_link(
        "office-001", experimental_copy
    )

    assert mock_gns3.TOPOLOGIES["office-001"] == reference_before


def test_repair_declined(monkeypatch, experimental_copy):
    damage_copy(experimental_copy)

    monkeypatch.setattr(agent, "get_projects", mock_gns3.get_projects)
    monkeypatch.setattr(agent, "get_topology", mock_gns3.get_topology)
    monkeypatch.setattr(agent, "check_missing_links",
                        __import__(
                            "GNS.network_diagnostics",
                            fromlist=["check_missing_links"]
                        ).check_missing_links)

    called = []
    monkeypatch.setattr(
        agent, "restore_missing_link",
        lambda *args: called.append(args)
    )
    monkeypatch.setattr("builtins.input", lambda _: "NO")

    state = {"repair_attempted": False}
    result = agent.execute_tool(
        "restore_missing_link",
        {"source_id": "office-001", "copy_id": experimental_copy},
        state
    )

    assert result["error"] == "REPAIR_DECLINED"
    assert state["repair_attempted"] is True
    assert called == []


def test_repeat_repair_blocked(monkeypatch):
    state = {"repair_attempted": True}
    result = agent.execute_tool(
        "restore_missing_link",
        {"source_id": "office-001", "copy_id": "copy-001"},
        state
    )

    assert result["error"] == "REPAIR_LIMIT_REACHED"
