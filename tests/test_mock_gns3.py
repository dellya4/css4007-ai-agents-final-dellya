from LLM.agent import execute_tool
from GNS.mock_gns3 import get_projects, get_topology


def test_get_projects():
    result = get_projects()

    assert "projects" in result
    assert len(result["projects"]) == 2


def test_get_existing_topology():
    result = get_topology("office-001")

    assert result["project_id"] == "office-001"
    assert len(result["topology"]["nodes"]) == 3
    assert len(result["topology"]["links"]) == 2


def test_unknown_project():
    result = get_topology("unknown-id")

    assert result["error"] == "PROJECT_NOT_FOUND"


def test_unknown_tool_is_blocked():
    result = execute_tool("delete_project", {})

    assert result["error"] == "UNKNOWN_TOOL"


def test_invalid_project_id():
    result = execute_tool(
        "get_topology",
        {"project_id": 123},
    )

    assert result["error"] == "Invalid project ID"
