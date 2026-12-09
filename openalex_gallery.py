"""Build an expanded real-data gallery from several OpenAlex queries."""

import os
from collections import Counter

import matplotlib.pyplot as plt

from citespace_style import (
    configure_style,
    draw_annual_production,
    draw_timezone,
    draw_timeline,
    setup_style,
)
from openalex_demo import build_keyword_graph, fetch_works, render_variant

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

QUERIES = [
    ("science_mapping", "science mapping"),
    ("bibliometrics", "bibliometrics"),
    ("research_evaluation", "research evaluation"),
    ("knowledge_graph", "knowledge graph"),
]


def graph_to_keywords(graph):
    return [
        {
            "word": node,
            "cluster": data["cluster"],
            "freq": data["freq"],
            "first": data["year"],
            "span": 1,
        }
        for node, data in graph.nodes(data=True)
    ]


def render_topic_views(works, graph, cluster_names):
    configure_style()
    keywords = graph_to_keywords(graph)

    fig, ax = plt.subplots(figsize=(11, 5.6))
    draw_timeline(ax, keywords, cluster_names, 2010, 2025,
                  "OpenAlex bibliometric mapping: keyword timeline")
    timeline = os.path.join(FIG_DIR, "openalex_timeline.png")
    fig.savefig(timeline, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5.6))
    draw_timezone(ax, keywords, cluster_names, 2010, 2025,
                  "OpenAlex bibliometric mapping: keyword timezone")
    timezone = os.path.join(FIG_DIR, "openalex_timezone.png")
    fig.savefig(timezone, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    counts = Counter(w.get("publication_year") for w in works if w.get("publication_year"))
    years = list(range(2010, 2026))
    values = [counts.get(year, 0) for year in years]
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    draw_annual_production(ax, years, values,
                           "OpenAlex bibliometric mapping: annual production")
    annual = os.path.join(FIG_DIR, "openalex_annual_production.png")
    fig.savefig(annual, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return [timeline, timezone, annual]


def main():
    setup_style()
    outputs = []
    for slug, query in QUERIES:
        works = fetch_works(query, 100)
        graph, cluster_names = build_keyword_graph(works, 50)
        path = render_variant(graph, cluster_names, f"openalex_{slug}.png", 1.0, 1.0, 1.0)
        outputs.append(path)
        print(f"{query}: works={len(works)} keywords={len(graph)} edges={graph.number_of_edges()}")

    works = fetch_works("bibliometric mapping", 150)
    graph, cluster_names = build_keyword_graph(works, 60)
    outputs.extend(render_topic_views(works, graph, cluster_names))

    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()
