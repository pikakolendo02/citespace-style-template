"""Fetch a small OpenAlex sample and render a dense CiteSpace-style keyword map.

This script is optional and requires network access. OpenAlex does not require
an API key for light use.
"""

import argparse
import json
import os
import re
import statistics
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

import matplotlib.pyplot as plt
import networkx as nx

from citespace_style import configure_style, draw_cluster_map, setup_style

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "that", "the", "to", "with", "using",
    "based", "study", "analysis", "research", "paper", "article",
}


def fetch_works(query, per_page):
    params = {
        "search": query,
        "per-page": str(per_page),
        "select": "id,title,publication_year,keywords,authorships,primary_location,cited_by_count",
    }
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "citespace-style-template/0.1 (https://github.com/pikakolendo02/citespace-style-template)"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response).get("results", [])


def title_terms(title):
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", title.lower())
    return [w for w in words if w not in STOPWORDS]


def build_keyword_graph(works, max_keywords=70):
    keyword_years = defaultdict(list)
    keyword_docs = defaultdict(list)
    doc_keywords = {}

    for doc in works:
        terms = []
        for item in doc.get("keywords", []):
            name = item.get("display_name", "").strip()
            if name:
                terms.append(name.lower())
        terms.extend(title_terms(doc.get("title", "")))
        terms = list(dict.fromkeys(terms))
        doc_keywords[doc["id"]] = terms
        for term in terms:
            keyword_years[term].append(doc.get("publication_year") or 0)
            keyword_docs[term].append(doc["id"])

    top_terms = [term for term, _ in Counter(
        {term: len(docs) for term, docs in keyword_docs.items()}
    ).most_common(max_keywords)]

    graph = nx.Graph()
    for term in top_terms:
        years = [y for y in keyword_years[term] if y]
        graph.add_node(
            term,
            freq=len(keyword_docs[term]),
            year=int(statistics.median(years)) if years else 2015,
            history=sorted(set(years))[-6:],
        )

    for terms in doc_keywords.values():
        selected = [term for term in terms if term in graph]
        for i, a in enumerate(selected):
            for b in selected[i + 1:]:
                if graph.has_edge(a, b):
                    graph[a][b]["weight"] += 1
                else:
                    graph.add_edge(a, b, weight=1)

    communities = list(nx.community.louvain_communities(graph, seed=7, weight="weight"))
    communities.sort(key=len, reverse=True)
    cluster_names = {}
    for cluster_id, community in enumerate(communities[:12]):
        for node in community:
            graph.nodes[node]["cluster"] = cluster_id
        top = sorted(community, key=lambda n: graph.nodes[n]["freq"], reverse=True)[:3]
        cluster_names[cluster_id] = " / ".join(top)

    isolated = [n for n in graph if "cluster" not in graph.nodes[n]]
    if isolated:
        cluster_id = len(cluster_names)
        for node in isolated:
            graph.nodes[node]["cluster"] = cluster_id
        cluster_names[cluster_id] = "other"

    return graph, cluster_names


def render_variant(graph, cluster_names, name, font_scale, node_scale, edge_scale):
    configure_style(font_scale=font_scale, node_scale=node_scale, edge_scale=edge_scale)
    pos = nx.spring_layout(graph, seed=17, k=0.58, iterations=260)
    fig, ax = plt.subplots(figsize=(12, 8))
    draw_cluster_map(
        ax, graph, pos, cluster_names, 2010, 2025,
        f"OpenAlex bibliometric mapping ({len(graph)} keywords)",
        color_mode="cluster",
    )
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default="bibliometric mapping")
    parser.add_argument("--per-page", type=int, default=150)
    parser.add_argument("--max-keywords", type=int, default=70)
    args = parser.parse_args()

    setup_style()
    works = fetch_works(args.query, args.per_page)
    if not works:
        raise SystemExit("OpenAlex returned no works.")
    graph, cluster_names = build_keyword_graph(works, args.max_keywords)
    print(f"works={len(works)} keywords={len(graph)} edges={graph.number_of_edges()} clusters={len(cluster_names)}")

    outputs = [
        render_variant(graph, cluster_names, "openalex_balanced.png", 1.0, 1.0, 1.0),
        render_variant(graph, cluster_names, "openalex_dense.png", 0.82, 0.72, 0.75),
        render_variant(graph, cluster_names, "openalex_presentation.png", 1.22, 1.30, 1.10),
    ]
    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()
