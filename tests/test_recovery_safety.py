from LLM import agent


SOURCE_ID = "reference-001"
COPY_ID = "experiment-001"

PROJECTS = {
    "projects": [
        {
            "project_id": SOURCE_ID,
            "name": "Office-Reference"
        },
        {
            "project_id": COPY_ID,
            "name": "Office-Test"
        }
    ]
}


def setup_projects(monkeypatch):
    monkeypatch.setattr(
        agent,
        "get_projects",
        lambda: PROJECTS
    )


def test_repair_unknown_project(monkeypatch):
    """An unknown destination must be rejected."""
    setup_projects(monkeypatch)

    result = agent.execute_tool(
        "restore_missing_link",
        {
            "source_id": SOURCE_ID,
            "copy_id": "nonexistent"
        },
        {"repair_attempted": False}
    )

    assert result["error"] == "PROJECT_NOT_FOUND"


def test_repair_invalid_reference(monkeypatch):
    """Only Office-Reference can be the source."""
    setup_projects(monkeypatch)

    result = agent.execute_tool(
        "restore_missing_link",
        {
            "source_id": COPY_ID,
            "copy_id": SOURCE_ID
        },
        {"repair_attempted": False}
    )

    assert result["error"] == "INVALID_REFERENCE"


def test_repair_with_no_missing_links(monkeypatch):
    """Do not repair an already correct topology."""
    setup_projects(monkeypatch)

    monkeypatch.setattr(
        agent,
        "check_missing_links",
        lambda *args: {
            "repair_needed": False
        }
    )

    result = agent.execute_tool(
        "restore_missing_link",
        {
            "source_id": SOURCE_ID,
            "copy_id": COPY_ID
        },
        {"repair_attempted": False}
    )

    assert result["error"] == "NO_REPAIR_NEEDED"


def test_multiple_missing_links_rejected(monkeypatch):
    """Only one missing link may be repaired per operation."""
    setup_projects(monkeypatch)

    monkeypatch.setattr(
        agent,
        "check_missing_links",
        lambda *args: {
            "repair_needed": True,
            "missing_links_count": 2,
            "missing_links": [
                {"source": "PC1", "target": "Switch1"},
                {"source": "PC2", "target": "Switch1"}
            ],
            "missing_nodes": [],
            "extra_nodes": [],
            "extra_links": []
        }
    )

    result = agent.execute_tool(
        "restore_missing_link",
        {
            "source_id": SOURCE_ID,
            "copy_id": COPY_ID
        },
        {"repair_attempted": False}
    )

    assert result["error"] == "UNSUPPORTED_RECOVERY"


def test_declined_repair_does_not_modify_network(monkeypatch):
    """Rejecting confirmation must not invoke the repair."""
    setup_projects(monkeypatch)

    monkeypatch.setattr(
        agent,
        "check_missing_links",
        lambda *args: {
            "repair_needed": True,
            "missing_links_count": 1,
            "missing_links": [
                {
                    "source": "PC2",
                    "source_port": 0,
                    "target": "Switch1",
                    "target_port": 1,
                    "count": 1
                }
            ],
            "missing_nodes": [],
            "extra_nodes": [],
            "extra_links": []
        }
    )

    calls = []

    monkeypatch.setattr(
        agent,
        "restore_missing_link",
        lambda *args: calls.append(args)
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "NO"
    )

    state = {"repair_attempted": False}

    result = agent.execute_tool(
        "restore_missing_link",
        {
            "source_id": SOURCE_ID,
            "copy_id": COPY_ID
        },
        state
    )

    assert result["error"] == "REPAIR_DECLINED"
    assert state["repair_attempted"] is True
    assert calls == []


def test_repair_attempt_limit():
    """Repeated repair calls must be blocked."""
    result = agent.execute_tool(
        "restore_missing_link",
        {
            "source_id": SOURCE_ID,
            "copy_id": COPY_ID
        },
        {"repair_attempted": True}
    )

    assert result["error"] == "REPAIR_LIMIT_REACHED"
