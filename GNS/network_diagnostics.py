
from GNS.topology_validation import compare_topologies


def check_node_status(project_id, fetch_topology):
    """
    Inspect device states without changing the network.
    """

    result = fetch_topology(project_id)

    if "error" in result:
        return result

    nodes = result["topology"]["nodes"]

    devices = []
    stopped_nodes = []
    unknown_nodes = []

    for node in nodes:
        status = node.get("status", "unknown")

        device = {
            "name": node["name"],
            "type": node["type"],
            "status": status
        }

        devices.append(device)

        if status == "stopped":
            stopped_nodes.append(node["name"])

        elif status == "unknown":
            unknown_nodes.append(node["name"])

    return {
        "project_id": project_id,
        "total_nodes": len(nodes),
        "stopped_nodes": stopped_nodes,
        "unknown_nodes": unknown_nodes,
        "devices": devices,
        "message": (
            "Device statuses retrieved successfully."
            if not unknown_nodes
            else "Some device statuses are unavailable."
        )
    }


def check_missing_links(
    source_id,
    copy_id,
    fetch_topology
):
    """
    Identify structural differences between a reference
    project and an experimental copy.

    This operation is read-only.
    """

    comparison = compare_topologies(
        source_id,
        copy_id,
        fetch_topology
    )

    if "error" in comparison:
        return comparison

    differences = comparison["differences"]

    missing_links = differences["missing_links"]
    extra_links = differences["extra_links"]

    missing_nodes = differences["missing_nodes"]
    extra_nodes = differences["extra_nodes"]

    missing_links_count = sum(
        item["count"] for item in missing_links
    )

    differences_detected = not comparison["match"]

    # Structural eligibility only.
    # Actual recovery still requires permission,
    # confirmation, node and port validation.
    recovery_supported = (
        missing_links_count == 1
        and not missing_nodes
        and not extra_nodes
        and not extra_links
    )

    return {
        "source_project_id": source_id,
        "copy_project_id": copy_id,

        "match": comparison["match"],

        "missing_links_count": missing_links_count,
        "missing_links": missing_links,
        "extra_links": extra_links,

        "missing_nodes": missing_nodes,
        "extra_nodes": extra_nodes,

        # Existing field, kept for compatibility.
        "repair_needed": bool(missing_links),

        "differences_detected": differences_detected,
        "recovery_supported": recovery_supported,

        "message": (
            "No structural differences detected."
            if not differences_detected
            else (
                "One missing link detected. "
                "Structural recovery conditions are satisfied."
                if recovery_supported
                else (
                    "Structural differences detected. "
                    "Automatic single-link recovery is not supported "
                    "for this difference set."
                )
            )
        )
    }