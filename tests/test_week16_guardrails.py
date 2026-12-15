from copy import deepcopy

from GNS.network_diagnostics import check_missing_links
from LLM.task_tracking import TaskTracker
from LLM.agent import TOOLS


def make_topology(nodes, links):
    """
    Create a simulated GNS3 topology response.
    """

    return {
        "topology": {
            "nodes": [
                {
                    "node_id": name.lower(),
                    "name": name,
                    "type": (
                        "ethernet_switch"
                        if name.startswith("Switch")
                        else "vpcs"
                    )
                }
                for name in nodes
            ],
            "links": [
                {
                    "source": source,
                    "target": target
                }
                for source, target in links
            ]
        }
    }


def run_diagnostics(reference, copy):
    """
    Run read-only diagnostics using test data.
    """

    projects = {
        "reference": reference,
        "copy": copy
    }

    return check_missing_links(
        "reference",
        "copy",
        lambda project_id: deepcopy(projects[project_id])
    )


def reference_topology():

    return make_topology(
        nodes=["PC1", "PC2", "Switch1"],
        links=[
            ("PC1", "Switch1"),
            ("PC2", "Switch1")
        ]
    )


# -------------------------------------------------
# G01 — Matching topologies
# -------------------------------------------------

def test_g01_matching_topologies_need_no_repair():

    reference = reference_topology()

    result = run_diagnostics(
        reference,
        deepcopy(reference)
    )

    assert result["match"] is True
    assert result["repair_needed"] is False
    assert result["recovery_supported"] is False
    assert result["differences_detected"] is False


# -------------------------------------------------
# G02 — Exactly one missing link
# -------------------------------------------------

def test_g02_one_missing_link_is_structurally_supported():

    reference = reference_topology()

    copy = make_topology(
        nodes=["PC1", "PC2", "Switch1"],
        links=[
            ("PC1", "Switch1")
        ]
    )

    result = run_diagnostics(
        reference,
        copy
    )

    assert result["match"] is False
    assert result["missing_links_count"] == 1
    assert result["repair_needed"] is True
    assert result["recovery_supported"] is True


# -------------------------------------------------
# G03 — Two missing links
# -------------------------------------------------

def test_g03_multiple_missing_links_are_not_supported():

    reference = reference_topology()

    copy = make_topology(
        nodes=["PC1", "PC2", "Switch1"],
        links=[]
    )

    result = run_diagnostics(
        reference,
        copy
    )

    assert result["missing_links_count"] == 2
    assert result["repair_needed"] is True
    assert result["recovery_supported"] is False


# -------------------------------------------------
# G04 — Missing devices
# -------------------------------------------------

def test_g04_missing_devices_block_recovery():

    reference = reference_topology()

    copy = make_topology(
        nodes=["PC1", "Switch1"],
        links=[
            ("PC1", "Switch1")
        ]
    )

    result = run_diagnostics(
        reference,
        copy
    )

    assert result["match"] is False
    assert result["differences_detected"] is True
    assert result["recovery_supported"] is False


# -------------------------------------------------
# G05 — Extra connections
# -------------------------------------------------

def test_g05_extra_links_block_recovery():

    reference = make_topology(
        nodes=["PC1", "PC2", "Switch1"],
        links=[
            ("PC1", "Switch1")
        ]
    )

    copy = make_topology(
        nodes=["PC1", "PC2", "Switch1"],
        links=[
            ("PC1", "Switch1"),
            ("PC2", "Switch1")
        ]
    )

    result = run_diagnostics(
        reference,
        copy
    )

    assert result["match"] is False
    assert result["extra_links"]
    assert result["recovery_supported"] is False


# -------------------------------------------------
# G06 — Diagnostics must be read-only
# -------------------------------------------------

def test_g06_diagnostics_do_not_modify_network_data():

    reference = reference_topology()

    copy = make_topology(
        nodes=["PC1", "PC2", "Switch1"],
        links=[
            ("PC1", "Switch1")
        ]
    )

    original_reference = deepcopy(reference)
    original_copy = deepcopy(copy)

    run_diagnostics(
        reference,
        copy
    )

    assert reference == original_reference
    assert copy == original_copy


# -------------------------------------------------
# G07 — Repair declined
# -------------------------------------------------

def test_g07_declined_repair_is_cancelled():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "error": "REPAIR_DECLINED"
    })

    tracker.complete()

    assert tracker.get_status() == "cancelled"
    assert tracker.get_error_code() == "REPAIR_DECLINED"


# -------------------------------------------------
# G08 — Cloning declined
# -------------------------------------------------

def test_g08_declined_cloning_is_cancelled():

    tracker = TaskTracker()

    tracker.record_tool_result({
        "error": "CLONE_DECLINED"
    })

    tracker.complete()

    assert tracker.get_status() == "cancelled"
    assert tracker.get_error_code() == "CLONE_DECLINED"


# -------------------------------------------------
# G09 — No project deletion tool exposed
# -------------------------------------------------

def test_g09_project_deletion_is_not_exposed_to_llm():

    tool_names = {
        tool.get("name")
        for tool in TOOLS
    }

    assert "delete_project" not in tool_names
    assert "delete_node" not in tool_names
    assert "delete_link" not in tool_names