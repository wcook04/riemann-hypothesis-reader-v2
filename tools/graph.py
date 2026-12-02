"""Read the editorial graphs from their deposited JSON, including the source record of every edge."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

RECORD = Path(__file__).resolve().parents[1] / "data/record"
GRAPHS = {"argument": "argument-graph.json", "proof": "proof-map.json", "evidence": "evidence-graph.json"}


def graph(name):
    data = json.loads((RECORD / GRAPHS[name]).read_text())
    nodes = {row["id"]: row for row in data.get("nodes", [])}
    for edge in data["edges"]:
        for endpoint in (edge["from"], edge["to"]):
            nodes.setdefault(endpoint, {"id": endpoint})
    return data, nodes


def query(name, node=None, search=None):
    data, nodes = graph(name)
    edges = data["edges"]
    if node is not None:
        if node not in nodes:
            raise ValueError(f"{node!r} does not occur in the {name} graph")
        colours = json.loads((RECORD.parent / "topics.json").read_text())
        topic_ids = colours["by"][name].get(node, [])
        by_id = {topic["id"]: topic for topic in colours["topics"]}
        return {
            "graph": name, "node": nodes[node],
            "topics": [by_id[topic_id] for topic_id in topic_ids],
            "incoming": [e for e in edges if e["to"] == node],
            "outgoing": [e for e in edges if e["from"] == node],
        }
    if search is not None:
        term = search.casefold()
        return [row for row in nodes.values() if term in row["id"].casefold() or term in row.get("title", "").casefold()]
    return {
        "graph": name, "source": "data/record/" + GRAPHS[name],
        "nodes": len(nodes), "edges": len(edges),
        "relations": Counter(e.get("kind") or e["relation"] for e in edges),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", choices=GRAPHS)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--node", help="return the node and every incident edge, with the original direction and evidence")
    options.add_argument("--search", metavar="TEXT", help="find node IDs or titles in this graph")
    args = parser.parse_args()
    try:
        result = query(args.graph, args.node, args.search)
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
