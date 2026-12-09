from copy import deepcopy

from GNS import mock_gns3
from GNS.network_diagnostics import (
    check_node_status,
    check_missing_links,
)


def test_node_status_mock():
    result = check_node_status(
        "office-001",
        mock_gns3.get_topology
    )

    assert result["total_nodes"] == 3
    assert len(result["unknown_nodes"]) == 3


def test_unknown_project_status():
    result = check_node_status(
        "missing-project",
        mock_gns3.get_topology
    )

    assert result["error"] == "PROJECT_NOT_FOUND"


def test_no_missing_links():
    result = check_missing_links(
        "office-001",
        "office-copy",
        lambda project_id: {
            "project_id": project_id,
            "topology": deepcopy(
                mock_gns3.TOPOLOGIES["office-001"]
            )
        }
    )

    assert result["match"] is True
    assert result["repair_needed"] is False
    assert result["missing_links_count"] == 0


def test_missing_link_detected():
    reference = deepcopy(
        mock_gns3.TOPOLOGIES["office-001"]
    )
    damaged = deepcopy(reference)

    damaged["links"].pop()

    def fetch(project_id):
        return {
            "project_id": project_id,
            "topology": (
                reference if project_id == "office-001"
                else damaged
            )
        }

    result = check_missing_links(
        "office-001",
        "office-copy",
        fetch
    )

    assert result["match"] is False
    assert result["repair_needed"] is True
    assert result["missing_links_count"] == 1


def test_diagnostics_do_not_modify_network():
    original = deepcopy(
        mock_gns3.TOPOLOGIES["office-001"]
    )

    check_node_status(
        "office-001",
        mock_gns3.get_topology
    )

    assert mock_gns3.TOPOLOGIES["office-001"] == original
