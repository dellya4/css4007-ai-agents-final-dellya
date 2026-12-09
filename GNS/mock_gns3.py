from copy import deepcopy
from uuid import uuid4
from GNS.topology_validation import compare_topologies


"""
Mock GNS3 data
"""

PROJECTS = [
    {
        "project_id": "office-001",
        "name": "Office-Reference",
    },
    {
        "project_id": "lab-002",
        "name": "Test-Lab",
    },
]

TOPOLOGIES = {
    "office-001": {
        "nodes": [
            {
                "node_id": "pc1",
                "name": "PC1",
                "type": "vpcs",
                "ip": "192.168.10.10",
            },
            {
                "node_id": "pc2",
                "name": "PC2",
                "type": "vpcs",
                "ip": "192.168.10.20",
            },
            {
                "node_id": "sw1",
                "name": "Switch1",
                "type": "ethernet_switch",
            },
        ],
        "links": [
            {"source": "pc1", "target": "sw1"},
            {"source": "pc2", "target": "sw1"},
        ],
    },
    "lab-002": {
        "nodes": [
            {
                "node_id": "pc3",
                "name": "Lab-PC",
                "type": "vpcs",
            },
            {
                "node_id": "sw2",
                "name": "Lab-Switch",
                "type": "ethernet_switch",
            },
        ],
        "links": [
            {"source": "pc3", "target": "sw2"},
        ],
    },
}


APPROVED_COPIES = set()


def get_projects():
    """Return available mock GNS3 projects."""
    return {"projects": PROJECTS}


def get_topology(project_id: str):
    """Return nodes and links for a selected project."""
    topology = TOPOLOGIES.get(project_id)

    if topology is None:
        return {
            "error": "PROJECT_NOT_FOUND",
            "message": f"Project {project_id} was not found.",
        }

    return {
        "project_id": project_id,
        "topology": topology,
    }


def duplicate_project(project_id: str, new_name: str):
    """Create an in-memory mock copy."""

    if not isinstance(project_id, str) or not project_id.strip():
        return {"error": "INVALID_PROJECT_ID"}

    if not isinstance(new_name, str) or not new_name.strip():
        return {"error": "INVALID_PROJECT_NAME"}

    new_name = new_name.strip()

    source = next(
        (p for p in PROJECTS if p["project_id"] == project_id),
        None
    )

    if source is None:
        return {"error": "PROJECT_NOT_FOUND"}

    if source["name"] != "Office-Reference":
        return {"error": "SOURCE_NOT_ALLOWED"}

    if new_name == source["name"]:
        return {"error": "INVALID_COPY_NAME"}

    if any(p["name"] == new_name for p in PROJECTS):
        return {"error": "NAME_ALREADY_EXISTS"}

    new_id = str(uuid4())

    PROJECTS.append({
        "project_id": new_id,
        "name": new_name
    })

    TOPOLOGIES[new_id] = deepcopy(
        TOPOLOGIES[project_id]
    )

    APPROVED_COPIES.add(new_id)

    return {
        "success": True,
        "source_project": source["name"],
        "source_project_id": project_id,
        "copy_name": new_name,
        "copy_project_id": new_id,
        "message": "Mock experimental copy created successfully."
    }


def restore_missing_link(source_id: str, copy_id: str):
    """Restore one missing link in an approved mock copy."""

    if source_id == copy_id:
        return {"error": "SAME_PROJECT"}

    if copy_id not in APPROVED_COPIES:
        return {"error": "RECOVERY_NOT_ALLOWED"}

    projects = {
        p["project_id"]: p["name"]
        for p in PROJECTS
    }

    if projects.get(source_id) != "Office-Reference":
        return {"error": "INVALID_REFERENCE"}

    if copy_id not in TOPOLOGIES:
        return {"error": "PROJECT_NOT_FOUND"}

    comparison = compare_topologies(
        source_id, copy_id, get_topology
    )

    if "error" in comparison:
        return comparison

    differences = comparison["differences"]
    missing = differences["missing_links"]

    if (
        len(missing) != 1
        or missing[0]["count"] != 1
        or differences["missing_nodes"]
        or differences["extra_nodes"]
        or differences["extra_links"]
    ):
        return {"error": "UNSUPPORTED_RECOVERY"}

    source_topology = TOPOLOGIES[source_id]
    copy_topology = TOPOLOGIES[copy_id]

    names = {
        node["node_id"]: node["name"]
        for node in source_topology["nodes"]
    }

    wanted = {
        (missing[0]["source"], missing[0]["source_port"]),
        (missing[0]["target"], missing[0]["target_port"])
    }

    candidates = []

    for link in source_topology["links"]:
        signature = {
            (names[link["source"]], link.get("source_port")),
            (names[link["target"]], link.get("target_port"))
        }

        if signature == wanted:
            candidates.append(link)

    if len(candidates) != 1:
        return {"error": "REFERENCE_LINK_NOT_UNIQUE"}

    original_link = candidates[0]

    # Translate source node IDs into copy node IDs.
    copy_ids_by_name = {}

    for node in copy_topology["nodes"]:
        copy_ids_by_name.setdefault(
            node["name"], []
        ).append(node["node_id"])

    restored = deepcopy(original_link)

    for field in ("source", "target"):
        original_name = names[original_link[field]]
        matches = copy_ids_by_name.get(original_name, [])

        if len(matches) != 1:
            return {"error": "COPY_NODE_NOT_UNIQUE"}

        restored[field] = matches[0]

    # Check port occupancy only when port metadata exists.
    for field in ("source", "target"):
        port = restored.get(f"{field}_port")

        if port is None:
            continue

        endpoint = (restored[field], port)

        for link in copy_topology["links"]:
            for side in ("source", "target"):
                used_port = link.get(f"{side}_port")

                if used_port is None:
                    continue

                occupied = (link[side], used_port)

                if occupied == endpoint:
                    return {"error": "PORT_ALREADY_OCCUPIED"}

    copy_topology["links"].append(restored)

    verification = compare_topologies(
        source_id, copy_id, get_topology
    )

    return {
        "success": verification.get("match") is True,
        "project_id": copy_id,
        "restored_link": missing[0],
        "verification": verification
    }

