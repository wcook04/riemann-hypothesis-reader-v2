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


# The opening diagram uses the same editorial landmarks and witnessed paths as
# the argument graph. It ships with the reader index, without the full graphs.
LANDMARKS = {
    "goal:rh": "The Riemann hypothesis",
    "sec:box:corollary:1": "Ordinary RH from the bound",
    "thm:criterion": "One-sided criterion",
    "lem:landau": None,
    "thm:choice": "Choice of twisting prime",
    "thm:onesided": "One-sided bound",
    "eq:M": "Main inequality (M)",
    "thm:A": None,
    "thm:B": None,
    "passage:integral-forms-long": "Theorem C · Long forms",
    "eq:seesaw": "Seesaw comparison",
    "eq:normalform": "Local theta normal form",
    "eq:CSdet": "Gram determinants",
    "prop:twoscale": "Two-scale identity",
}
PAPER_RECORDS = {"goal:rh": "01-t003", "sec:box:corollary:1": "02-n043"}
PAPER_LABELS = {
    "passage:integral-forms-long": "thm:C",
    "sec:dirichlet:theorem:1": "thm:dirichlet",
}


def reader_overview(record, index):
    """Project the short-paper reading route and validate every visible card."""
    argument = json.loads((record / GRAPHS["argument"]).read_bytes())
    proof = json.loads((record / GRAPHS["proof"]).read_bytes())
    titles = {node["id"]: node["title"] for node in proof["nodes"]}
    incoming, neighbors = {}, {}
    for edge in argument["edges"]:
        source, target = edge["from"], edge["to"]
        relation = edge["relation"]
        if relation in {"bounds", "chooses", "proves", "uses"}:
            incoming.setdefault(target, []).append(source)
        if relation in {"bounds", "checks", "chooses", "illustrates", "proves", "uses"}:
            neighbors.setdefault(source, []).append(target)
            neighbors.setdefault(target, []).append(source)
    goal = "goal:rh"
    edges, nodes = [], [goal]
    for target in nodes:
        visited = {target}
        queue = [(target, [])]
        for at, via in queue:
            for source in incoming.get(at, []):
                if source in visited:
                    continue
                visited.add(source)
                if source in LANDMARKS:
                    edges.append({"from": source, "to": target, "via": via[::-1]})
                    if source not in nodes:
                        nodes.append(source)
                else:
                    queue.append((source, [*via, source]))
    if set(nodes) != LANDMARKS.keys():
        raise ValueError("The opening proof overview lost a landmark")
    steps = dict.fromkeys([*nodes, *(step for edge in edges for step in edge["via"])])
    routes = {}
    for key in steps:
        if record_id := PAPER_RECORDS.get(key):
            routes[key] = {**index["rowLocations"][record_id], "record": record_id}
        else:
            label = PAPER_LABELS.get(key, key)
            if location := index["labels"].get(label):
                routes[key] = {"kind": location["kind"], "id": location["id"], "label": label}
    if not set(nodes) <= routes.keys():
        raise ValueError(f"Landmarks without short-paper targets: {set(nodes) - routes.keys()}")
    by_section = {}
    for section in index["sections"]:
        key = section["id"]
        direct = [
            node for node in nodes
            if routes[node]["kind"] == "section" and routes[node]["id"] == key
        ]
        if direct:
            node = next((node for node in direct if node.startswith("thm:")), direct[0])
            by_section[key] = {"node": node, "exact": True}
            continue
        # Find the nearest landmark by recorded argument edges. Sections such
        # as References have no proof step to highlight.
        queue = []
        for node in neighbors:
            place = index["labels"].get(PAPER_LABELS.get(node, node))
            if place and place["kind"] == "section" and place["id"] == key:
                queue.append(node)
        seen = set(queue)
        for node in queue:
            if node in LANDMARKS:
                by_section[key] = {"node": node, "exact": False}
                break
            for neighbor in neighbors.get(node, []):
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)
    return {
        "goal": goal,
        "bySection": by_section,
        "nodes": nodes,
        "edges": edges,
        "titles": {key: LANDMARKS.get(key) or titles.get(key, key) for key in steps},
        "routes": routes,
    }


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
