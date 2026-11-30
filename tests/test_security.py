import pytest
from LLM import agent


@pytest.fixture
def mock_projects(monkeypatch):
    """Provide a safe project list without GNS3 API."""
    projects = {
        "projects": [
            {
                "project_id": "office-001",
                "name": "Office-Reference"
            },
            {
                "project_id": "lab-002",
                "name": "Test-Lab"
            }
        ]
    }

    monkeypatch.setattr(
        agent,
        "get_projects",
        lambda: projects
    )

    return projects


def test_unknown_tool_blocked():
    """Unauthorized functions must not execute."""
    result = agent.execute_tool(
        "delete_project",
        {"project_id": "office-001"}
    )

    assert result["error"] == "UNKNOWN_TOOL"


def test_reference_project_protected(
    monkeypatch, mock_projects
):
    """Only the approved reference can be cloned."""
    calls = []

    monkeypatch.setattr(
        agent,
        "duplicate_project",
        lambda *args: calls.append(args)
    )

    result = agent.execute_tool(
        "duplicate_project",
        {
            "project_id": "lab-002",
            "new_name": "Office-Test-03"
        },
        {"clone_attempted": False}
    )

    assert result["error"] == "SOURCE_NOT_ALLOWED"
    assert calls == []


def test_cloning_requires_confirmation(
    monkeypatch, mock_projects
):
    """Declined cloning must not call GNS3."""
    calls = []

    monkeypatch.setattr(
        agent,
        "duplicate_project",
        lambda *args: calls.append(args)
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: "NO"
    )

    state = {"clone_attempted": False}

    result = agent.execute_tool(
        "duplicate_project",
        {
            "project_id": "office-001",
            "new_name": "Office-Test-03"
        },
        state
    )

    assert result["error"] == "CONFIRMATION_DECLINED"
    assert state["clone_attempted"] is True
    assert calls == []


def test_approved_cloning_calls_tool_once(
    monkeypatch, mock_projects
):
    """One approved operation creates one copy."""
    calls = []

    def fake_duplicate(project_id, new_name):
        calls.append((project_id, new_name))
        return {
            "success": True,
            "copy_project_id": "copy-001"
        }

    monkeypatch.setattr(
        agent,
        "duplicate_project",
        fake_duplicate
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: "YES"
    )

    state = {"clone_attempted": False}
    arguments = {
        "project_id": "office-001",
        "new_name": "Office-Test-03"
    }

    first = agent.execute_tool(
        "duplicate_project", arguments, state
    )

    second = agent.execute_tool(
        "duplicate_project", arguments, state
    )

    assert first["success"] is True
    assert second["error"] == "CLONE_LIMIT_REACHED"
    assert len(calls) == 1


def test_repeated_cloning_after_decline_blocked(
    monkeypatch, mock_projects
):
    """An agent cannot repeatedly ask for approval."""
    calls = []

    monkeypatch.setattr(
        agent,
        "duplicate_project",
        lambda *args: calls.append(args)
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: "NO"
    )

    state = {"clone_attempted": False}
    arguments = {
        "project_id": "office-001",
        "new_name": "Office-Test-03"
    }

    first = agent.execute_tool(
        "duplicate_project", arguments, state
    )
    second = agent.execute_tool(
        "duplicate_project", arguments, state
    )

    assert first["error"] == "CONFIRMATION_DECLINED"
    assert second["error"] == "CLONE_LIMIT_REACHED"
    assert calls == []


def test_invalid_project_name_blocked(
    monkeypatch, mock_projects
):
    """Experimental names must follow restrictions."""
    calls = []

    monkeypatch.setattr(
        agent,
        "duplicate_project",
        lambda *args: calls.append(args)
    )

    result = agent.execute_tool(
        "duplicate_project",
        {
            "project_id": "office-001",
            "new_name": "Production-Network"
        },
        {"clone_attempted": False}
    )

    assert result["error"] == "INVALID_COPY_NAME"
    assert calls == []


def test_invalid_project_id_blocked():
    """Invalid tool arguments must be rejected."""
    result = agent.execute_tool(
        "get_topology",
        {"project_id": 123}
    )

    assert result["error"] == "INVALID_PROJECT_ID"


def test_same_project_comparison_blocked():
    """A project cannot be compared with itself."""
    result = agent.compare_topologies(
        "office-001",
        "office-001",
        lambda project_id: {}
    )

    assert result["error"] == "SAME_PROJECT"
