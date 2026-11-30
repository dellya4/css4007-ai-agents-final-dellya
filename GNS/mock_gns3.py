from copy import deepcopy
from uuid import uuid4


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

    return {
        "success": True,
        "source_project": source["name"],
        "source_project_id": project_id,
        "copy_name": new_name,
        "copy_project_id": new_id,
        "message": "Mock experimental copy created successfully."
    }

