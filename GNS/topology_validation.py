
from collections import Counter


def normalize_topology(result):
    """Convert a topology response to comparable structures."""

    if "error" in result:
        raise ValueError(result["error"])

    topology = result["topology"]
    raw_nodes = topology["nodes"]
    raw_links = topology["links"]

    node_names = {
        node["node_id"]: node["name"]
        for node in raw_nodes
    }

    nodes = Counter(
        (node["name"], node["type"])
        for node in raw_nodes
    )

    links = Counter()

    for link in raw_links:
        # Real mode uses readable node names
        # Mock mode originally uses node IDs
        source = node_names.get(
            link["source"], link["source"]
        )
        target = node_names.get(
            link["target"], link["target"]
        )

        source_port = link.get("source_port")
        target_port = link.get("target_port")

        # A network link is bidirectional
        endpoints = tuple(sorted(
            [(source, source_port),
             (target, target_port)],
            key=lambda x: (
                x[0], -1 if x[1] is None else x[1]
            )
        ))

        links[endpoints] += 1

    return nodes, links


def compare_topologies(source_id, copy_id, fetch_topology):
    """
    Compare two projects using an injected data provider.

    fetch_topology is get_topology from real or mock mode.
    """

    if source_id == copy_id:
        return {
            "error": "SAME_PROJECT",
            "message": "Source and copy IDs must be different."
        }

    try:
        source = fetch_topology(source_id)
        copy = fetch_topology(copy_id)

        source_nodes, source_links = normalize_topology(source)
        copy_nodes, copy_links = normalize_topology(copy)

    except (KeyError, TypeError, ValueError) as error:
        return {
            "error": "TOPOLOGY_COMPARISON_FAILED",
            "message": str(error)
        }

    def describe_links(counter):
        output = []

        for endpoints, count in counter.items():
            a, b = endpoints
            output.append({
                "source": a[0],
                "source_port": a[1],
                "target": b[0],
                "target_port": b[1],
                "count": count
            })

        return sorted(
            output,
            key=lambda item: (
                item["source"],
                item["target"],
                str(item["source_port"]),
                str(item["target_port"])
            )
        )

    missing_nodes = source_nodes - copy_nodes
    extra_nodes = copy_nodes - source_nodes

    missing_links = source_links - copy_links
    extra_links = copy_links - source_links

    match = not any([
        missing_nodes,
        extra_nodes,
        missing_links,
        extra_links
    ])

    return {
        "match": match,
        "source_project_id": source_id,
        "copy_project_id": copy_id,
        "source_node_count": source_nodes.total(),
        "copy_node_count": copy_nodes.total(),
        "source_link_count": source_links.total(),
        "copy_link_count": copy_links.total(),
        "differences": {
            "missing_nodes": [
                {"name": name, "type": kind, "count": count}
                for (name, kind), count in missing_nodes.items()
            ],
            "extra_nodes": [
                {"name": name, "type": kind, "count": count}
                for (name, kind), count in extra_nodes.items()
            ],
            "missing_links": describe_links(missing_links),
            "extra_links": describe_links(extra_links)
        }
    }
