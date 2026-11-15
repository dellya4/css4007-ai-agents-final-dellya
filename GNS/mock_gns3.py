"""
Mock GNS3 data for Week 11.
Real GNS3 REST API integration will be added later.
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
