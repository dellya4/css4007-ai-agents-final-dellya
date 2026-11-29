
import os
import requests

from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv

load_dotenv()

GNS3_URL = os.getenv(
    "GNS3_URL",
    "http://127.0.0.1:3080"
).rstrip("/")

GNS3_USERNAME = os.getenv("GNS3_USERNAME", "")
GNS3_PASSWORD = os.getenv("GNS3_PASSWORD", "")

auth = (
    HTTPBasicAuth(GNS3_USERNAME, GNS3_PASSWORD)
    if GNS3_USERNAME and GNS3_PASSWORD
    else None
)


def gns3_get(endpoint):
    """Send an authenticated request to GNS3."""
    response = requests.get(
        f"{GNS3_URL}{endpoint}",
        auth=auth,
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def get_projects():
    """Return a compact list of real GNS3 projects."""
    projects = gns3_get("/v2/projects")

    return {
        "projects": [
            {
                "project_id": p["project_id"],
                "name": p["name"]
            }
            for p in projects
        ]
    }


def get_topology(project_id):
    """Return only relevant topology information."""
    projects = get_projects()["projects"]

    if not any(
        p["project_id"] == project_id
        for p in projects
    ):
        return {
            "error": "PROJECT_NOT_FOUND",
            "message": "The requested project does not exist."
        }

    raw_nodes = gns3_get(
        f"/v2/projects/{project_id}/nodes"
    )

    raw_links = gns3_get(
        f"/v2/projects/{project_id}/links"
    )

    nodes = [
        {
            "node_id": node["node_id"],
            "name": node["name"],
            "type": node["node_type"],
            "status": node.get("status", "unknown")
        }
        for node in raw_nodes
    ]

    # Convert GNS3 node IDs into readable names.
    node_names = {
        node["node_id"]: node["name"]
        for node in nodes
    }

    links = []

    for link in raw_links:
        endpoints = link.get("nodes", [])

        if len(endpoints) != 2:
            continue

        source = endpoints[0]
        target = endpoints[1]

        links.append({
            "source": node_names.get(
                source["node_id"],
                source["node_id"]
            ),
            "source_port": source.get("port_number"),
            "target": node_names.get(
                target["node_id"],
                target["node_id"]
            ),
            "target_port": target.get("port_number")
        })

    return {
        "project_id": project_id,
        "summary": {
            "node_count": len(nodes),
            "link_count": len(raw_links)
        },
        "topology": {
            "nodes": nodes,
            "links": links
        }
    }
