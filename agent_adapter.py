"""Agent-friendly adapters for CiteSpace-style rendering.

Python API:
    render_keyword_map(payload) -> dict
    render_openalex_map(payload) -> dict

CLI:
    echo '{"nodes": ...}' | citespace-agent
    citespace-agent --input job.json --mode keyword
"""

import argparse
import json
import os
import sys

import matplotlib.pyplot as plt
import networkx as nx

from citespace_style import configure_style, draw_cluster_map, setup_style


def _style_from_payload(payload):
    style = payload.get("style") or {}
    configure_style(
        font_scale=float(style.get("font_scale", 1.0)),
        node_scale=float(style.get("node_scale", 1.0)),
        edge_scale=float(style.get("edge_scale", 1.0)),
    )
    return {
        "font_scale": float(style.get("font_scale", 1.0)),
        "node_scale": float(style.get("node_scale", 1.0)),
        "edge_scale": float(style.get("edge_scale", 1.0)),
    }


def _graph_from_payload(payload):
    nodes = payload.get("nodes") or []
    if not nodes:
        raise ValueError("payload.nodes must contain at least one node")

    graph = nx.Graph()
    for item in nodes:
        node_id = str(item["id"])
        graph.add_node(
            node_id,
            cluster=int(item.get("cluster", 0)),
            freq=float(item.get("freq", 1)),
            year=int(item.get("year", 2015)),
            history=item.get("history") or None,
        )

    for edge in payload.get("edges") or []:
        source = str(edge["source"])
        target = str(edge["target"])
        if source not in graph or target not in graph:
            raise ValueError(f"edge references unknown node: {source} -> {target}")
        if source == target:
            continue
        graph.add_edge(source, target, weight=float(edge.get("weight", 1)))
    return graph


def render_keyword_map(payload):
    """Render a keyword/network map from a JSON-serializable payload."""
    setup_style()
    style = _style_from_payload(payload)
    graph = _graph_from_payload(payload)
    cluster_names = {
        int(k): str(v) for k, v in (payload.get("cluster_names") or {}).items()
    }
    if not cluster_names:
        cluster_names = {
            c: f"cluster {c}" for c in sorted({d["cluster"] for _, d in graph.nodes(data=True)})
        }

    year_range = payload.get("year_range") or [2010, 2025]
    ymin, ymax = int(year_range[0]), int(year_range[1])
    seed = int(payload.get("seed", 7))
    pos = nx.spring_layout(graph, seed=seed, k=float(payload.get("layout_k", 0.55)),
                           iterations=int(payload.get("layout_iterations", 180)))

    figsize = payload.get("figsize") or [10.5, 7.0]
    fig, ax = plt.subplots(figsize=(float(figsize[0]), float(figsize[1])))
    draw_cluster_map(
        ax,
        graph,
        pos,
        cluster_names,
        ymin,
        ymax,
        str(payload.get("title", "Keyword co-occurrence")),
        burst_nodes=payload.get("burst_nodes") or [],
        central_nodes=payload.get("central_nodes") or [],
        color_mode=payload.get("color_mode", "cluster"),
        show_node_labels=payload.get("show_node_labels"),
    )

    output = os.path.abspath(str(payload.get("output", "citespace_map.png")))
    os.makedirs(os.path.dirname(output), exist_ok=True)
    dpi = int(payload.get("dpi", 180))
    fig.savefig(output, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    return {
        "ok": True,
        "output": output,
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "clusters": len(cluster_names),
        "style": style,
        "color_mode": payload.get("color_mode", "cluster"),
        "year_range": [ymin, ymax],
    }


def render_openalex_map(payload):
    """Fetch OpenAlex works and render a keyword map, returning a JSON manifest."""
    from openalex_demo import build_keyword_graph, fetch_works, render_variant

    setup_style()
    style = _style_from_payload(payload)
    works = fetch_works(
        str(payload.get("query", "bibliometric mapping")),
        int(payload.get("per_page", 100)),
    )
    if not works:
        raise ValueError("OpenAlex returned no works")
    graph, cluster_names = build_keyword_graph(
        works, int(payload.get("max_keywords", 60))
    )
    output = str(payload.get("output", "openalex_map.png"))
    path = render_variant(
        graph,
        cluster_names,
        os.path.basename(output),
        style["font_scale"],
        style["node_scale"],
        style["edge_scale"],
    )
    return {
        "ok": True,
        "output": os.path.abspath(path),
        "works": len(works),
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "clusters": len(cluster_names),
        "style": style,
        "query": payload.get("query", "bibliometric mapping"),
    }


def main():
    parser = argparse.ArgumentParser(description="Render CiteSpace-style maps from JSON")
    parser.add_argument("--input", help="JSON file; if omitted, read stdin")
    parser.add_argument("--mode", choices=["keyword", "openalex"], default="keyword")
    args = parser.parse_args()

    try:
        if args.input:
            with open(args.input, "r", encoding="utf-8") as handle:
                payload = json.load(handle)
        else:
            payload = json.load(sys.stdin)
        if args.mode == "openalex":
            result = render_openalex_map(payload)
        else:
            result = render_keyword_map(payload)
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    except Exception as exc:
        json.dump({"ok": False, "error": str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
