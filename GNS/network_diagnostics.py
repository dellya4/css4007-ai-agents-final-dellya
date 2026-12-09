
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
    Identify missing network links in the experimental copy.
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

    return {
        "source_project_id": source_id,
        "copy_project_id": copy_id,
        "match": comparison["match"],
        "missing_links_count": sum(
            item["count"] for item in missing_links
        ),
        "missing_links": missing_links,
        "extra_links": extra_links,
        "missing_nodes": differences["missing_nodes"],
        "extra_nodes": differences["extra_nodes"],
        "repair_needed": bool(missing_links),
        "message": (
            "Missing network connections detected."
            if missing_links
            else "No missing network connections detected."
        )
    }
