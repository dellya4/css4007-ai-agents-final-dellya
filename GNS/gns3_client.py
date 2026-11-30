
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


def duplicate_project(project_id: str, new_name: str):
    """
    Create a separate experimental copy of a GNS3 project.

    The reference project is never modified.
    """

    # 1. Validate input
    if not isinstance(project_id, str) or not project_id.strip():
        return {
            "error": "INVALID_PROJECT_ID"
        }

    if not isinstance(new_name, str) or not new_name.strip():
        return {
            "error": "INVALID_PROJECT_NAME"
        }

    new_name = new_name.strip()

    # 2. Read available projects
    projects = get_projects()["projects"]

    source = next(
        (p for p in projects if p["project_id"] == project_id),
        None
    )

    if source is None:
        return {
            "error": "PROJECT_NOT_FOUND"
        }

    # 3. Allow cloning only the reference network
    if source["name"] != "Office-Reference":
        return {
            "error": "SOURCE_NOT_ALLOWED",
            "message": "Only Office-Reference can be cloned."
        }

    # 4. Prevent duplicate names
    if any(p["name"] == new_name for p in projects):
        return {
            "error": "NAME_ALREADY_EXISTS"
        }

    if new_name == source["name"]:
        return {
            "error": "INVALID_COPY_NAME"
        }

    # 5. Check that all source nodes are stopped
    topology = get_topology(project_id)

    active_nodes = [
        node["name"]
        for node in topology["topology"]["nodes"]
        if node["status"] not in ("stopped", "suspended")
        and node["type"] != "ethernet_switch"
    ]

    if active_nodes:
        return {
            "error": "SOURCE_NODES_RUNNING",
            "message": "Stop source nodes before cloning.",
            "active_nodes": active_nodes
        }

    # 6. Duplicate project using GNS3 REST API
    response = requests.post(
        f"{GNS3_URL}/v2/projects/{project_id}/duplicate",
        json={
            "name": new_name,
            "auto_start": False
        },
        auth=auth,
        timeout=60
    )

    response.raise_for_status()

    new_project = response.json()

    # 7. Validate the response
    copy_id = new_project.get("project_id")

    if not copy_id or copy_id == project_id:
        return {
            "error": "INVALID_DUPLICATE_RESPONSE",
            "message": "The new project ID is missing or invalid."
        }

    return {
        "success": True,
        "source_project": source["name"],
        "source_project_id": project_id,
        "copy_name": new_project["name"],
        "copy_project_id": copy_id,
        "message": "Experimental copy created successfully."
    }
