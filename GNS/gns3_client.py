import os
import requests

from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
from GNS.topology_validation import compare_topologies

from GNS.project_registry import (
    RegistryError,
    register_experimental_project,
    is_registered_experimental_project
)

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

    # Register only a successfully created GNS3 copy.
    # Confirm its ID and name with the GNS3 API.

    try:
        current_projects = get_projects()["projects"]

        created_copy = next(
            (
                p for p in current_projects
                if p["project_id"] == copy_id
            ),
            None
        )

        if (
                created_copy is None
                or created_copy["name"] != new_name
        ):
            raise RegistryError(
                "Created copy could not be verified."
            )

        reference_id = project_id

        register_experimental_project(
            project_id=copy_id,
            name=new_name,
            source_project_id=project_id,
            reference_project_id=reference_id
        )

    except (RegistryError, requests.RequestException) as error:

        return {
            "success": True,
            "source_project": source["name"],
            "source_project_id": project_id,
            "copy_name": new_name,
            "copy_project_id": copy_id,
            "registered": False,
            "error": "REGISTRATION_FAILED",
            "message": (
                "The GNS3 copy was created, but automatic "
                "registration failed. Recovery is not "
                "automatically authorized for this copy."
            )
        }

    return {
        "success": True,
        "source_project": source["name"],
        "source_project_id": project_id,
        "copy_name": new_name,
        "copy_project_id": copy_id,
        "registered": True,
        "message": (
            "Experimental copy created and "
            "registered successfully."
        )
    }


def restore_missing_link(source_id: str, copy_id: str):
    """Restore one missing link in an approved GNS3 copy."""

    approved = {
        value.strip()
        for value in os.getenv(
            "GNS3_RECOVERY_PROJECT_IDS", ""
        ).split(",")
        if value.strip()
    }

    if not isinstance(source_id, str) or not isinstance(copy_id, str):
        return {"error": "INVALID_PROJECT_ID"}

    if source_id == copy_id:
        return {"error": "SAME_PROJECT"}

    # Explicitly protect the reference project.
    projects = {
        p["project_id"]: p["name"]
        for p in get_projects()["projects"]
    }

    if projects.get(source_id) != "Office-Reference":
        return {"error": "INVALID_REFERENCE"}

    if copy_id not in projects:
        return {"error": "PROJECT_NOT_FOUND"}

    if projects[copy_id] == "Office-Reference":
        return {"error": "REFERENCE_PROTECTED"}

    # Two independent sources of recovery permission:
    # 1. Manually approved projects from .env
    # 2. Experimental copies registered by the agent

    manually_approved = copy_id in approved

    registered_copy = is_registered_experimental_project(
        project_id=copy_id,
        reference_project_id=source_id
    )

    if not (manually_approved or registered_copy):
        return {
            "error": "RECOVERY_NOT_ALLOWED",
            "message": (
                "Project is not in the manual approval "
                "list or the experimental project registry."
            )
        }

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
        return {
            "error": "UNSUPPORTED_RECOVERY",
            "message": (
                "Recovery requires exactly one missing "
                "link and no other topology differences."
            )
        }

    expected = missing[0]

    # Read full GNS3 metadata only for the repair operation.
    source_nodes = gns3_get(
        f"/v2/projects/{source_id}/nodes"
    )
    source_links = gns3_get(
        f"/v2/projects/{source_id}/links"
    )
    copy_nodes = gns3_get(
        f"/v2/projects/{copy_id}/nodes"
    )
    copy_links = gns3_get(
        f"/v2/projects/{copy_id}/links"
    )

    source_by_id = {
        n["node_id"]: n for n in source_nodes
    }

    def endpoint_signature(endpoint):
        node = source_by_id[endpoint["node_id"]]
        return (node["name"], endpoint["port_number"])

    wanted = {
        (expected["source"], expected["source_port"]),
        (expected["target"], expected["target_port"])
    }

    candidates = []

    for link in source_links:
        endpoints = link.get("nodes", [])
        if len(endpoints) != 2:
            continue

        if {
            endpoint_signature(e)
            for e in endpoints
        } == wanted:
            candidates.append(endpoints)

    if len(candidates) != 1:
        return {"error": "REFERENCE_LINK_NOT_UNIQUE"}

    source_endpoints = candidates[0]
    copy_by_name = {}

    for node in copy_nodes:
        copy_by_name.setdefault(node["name"], []).append(node)

    new_endpoints = []

    for endpoint in source_endpoints:
        original = source_by_id[endpoint["node_id"]]
        matches = copy_by_name.get(original["name"], [])

        if len(matches) != 1:
            return {"error": "COPY_NODE_NOT_UNIQUE"}

        copy_node = matches[0]

        if copy_node["node_type"] != original["node_type"]:
            return {"error": "NODE_TYPE_MISMATCH"}

        if (
            copy_node.get("status") not in ("stopped", "suspended")
            and copy_node["node_type"] != "ethernet_switch"
        ):
            return {"error": "STOP_COPY_NODES_FIRST"}

        adapter = endpoint["adapter_number"]
        port = endpoint["port_number"]

        supported_ports = {
            (p["adapter_number"], p["port_number"])
            for p in copy_node.get("ports", [])
        }

        if (adapter, port) not in supported_ports:
            return {"error": "PORT_NOT_AVAILABLE"}

        for existing_link in copy_links:
            for used in existing_link.get("nodes", []):
                if (
                    used["node_id"] == copy_node["node_id"]
                    and used["adapter_number"] == adapter
                    and used["port_number"] == port
                ):
                    return {"error": "PORT_ALREADY_OCCUPIED"}

        new_endpoints.append({
            "node_id": copy_node["node_id"],
            "adapter_number": adapter,
            "port_number": port
        })

    response = requests.post(
        f"{GNS3_URL}/v2/projects/{copy_id}/links",
        json={"nodes": new_endpoints},
        auth=auth,
        timeout=30
    )

    response.raise_for_status()
    created = response.json()

    verification = compare_topologies(
        source_id, copy_id, get_topology
    )

    return {
        "success": verification.get("match") is True,
        "link_id": created.get("link_id"),
        "project_id": copy_id,
        "restored_link": expected,
        "verification": verification
    }

