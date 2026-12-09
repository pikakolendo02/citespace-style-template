import os
import tempfile
import unittest

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import networkx as nx

from agent_adapter import render_keyword_map
from citespace_style import (
    configure_style,
    draw_annual_production,
    draw_burst,
    draw_circular_view,
    draw_citation_context,
    draw_cluster_map,
    draw_dual_map_overlay,
    draw_landscape,
    draw_structural_variation,
    es,
    fs,
    ns,
    setup_style,
)


class StyleTemplateSmokeTests(unittest.TestCase):
    def setUp(self):
        setup_style()
        configure_style()
        self.graph = nx.Graph()
        self.graph.add_node("alpha", cluster=0, freq=30, year=2015, history=[2015, 2017])
        self.graph.add_node("beta", cluster=0, freq=20, year=2016, history=[2016, 2018])
        self.graph.add_node("gamma", cluster=1, freq=25, year=2018, history=[2018, 2020])
        self.graph.add_edge("alpha", "beta", weight=4)
        self.graph.add_edge("beta", "gamma", weight=3)
        self.pos = nx.spring_layout(self.graph, seed=3)
        self.cluster_names = {0: "cluster a", 1: "cluster b"}

    def tearDown(self):
        plt.close("all")
        configure_style()

    def test_style_scaling(self):
        configure_style(font_scale=1.2, node_scale=1.5, edge_scale=0.8)
        self.assertAlmostEqual(fs(10), 12)
        self.assertAlmostEqual(ns(20), 30)
        self.assertAlmostEqual(es(2), 1.6)

    def test_agent_adapter_render(self):
        payload = {
            "title": "agent map",
            "year_range": [2010, 2025],
            "cluster_names": {"0": "alpha", "1": "beta"},
            "nodes": [
                {"id": "a", "cluster": 0, "freq": 20, "year": 2015},
                {"id": "b", "cluster": 1, "freq": 15, "year": 2018},
            ],
            "edges": [{"source": "a", "target": "b", "weight": 3}],
            "style": {"font_scale": 1.1, "node_scale": 1.2, "edge_scale": 0.9},
            "output": os.path.join(tempfile.gettempdir(), "citespace_agent_test.png"),
        }
        result = render_keyword_map(payload)
        self.assertTrue(result["ok"])
        self.assertTrue(os.path.exists(result["output"]))
        self.assertEqual(result["nodes"], 2)
        self.assertEqual(result["edges"], 1)

    def test_cluster_map_render(self):
        fig, ax = plt.subplots()
        draw_cluster_map(ax, self.graph, self.pos, self.cluster_names, 2010, 2025,
                         "cluster map", burst_nodes=["alpha"], central_nodes=["beta"],
                         color_mode="cluster")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cluster.png")
            fig.savefig(path)
            self.assertTrue(os.path.exists(path))

    def test_annual_and_burst_render(self):
        fig, ax = plt.subplots()
        draw_annual_production(ax, [2019, 2020, 2021], [10, 15, 12], "annual")
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "annual.png"))
        plt.close(fig)

        bursts = [{"word": "alpha", "first": 2019, "begin": 2020, "end": 2021, "strength": 2.5}]
        fig, ax = plt.subplots()
        draw_burst(ax, bursts, 2019, 2021, "burst")
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "burst.png"))
        plt.close(fig)

    def test_extended_views_render(self):
        fig, ax = plt.subplots()
        draw_dual_map_overlay(
            ax,
            [("A", 1.0, 4.0, 80, "#D64545"), ("B", 2.0, 2.0, 60, "#2F6FB5")],
            [("C", 7.0, 3.0, 70, "#54A24B")],
            [("A", "C", 2, "#D64545")],
            "dual map",
        )
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "dual.png"))
        plt.close(fig)

        fig, ax = plt.subplots()
        draw_circular_view(ax, self.graph, self.pos, self.cluster_names, "circular")
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "circular.png"))
        plt.close(fig)

        fig, ax = plt.subplots()
        draw_citation_context(
            ax,
            [{"citing": "P1", "relation": "support"}, {"citing": "P2", "relation": "contrast"}],
            "Ref A",
            "context",
        )
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "context.png"))
        plt.close(fig)

        fig, ax = plt.subplots()
        draw_structural_variation(ax, self.graph, self.pos, self.cluster_names, 2010, 2025,
                                  "structural", boundary_nodes=["beta"],
                                  critical_path=["alpha", "beta", "gamma"])
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "structural.png"))
        plt.close(fig)

    def test_landscape_render(self):
        fig = plt.figure()
        ax = fig.add_subplot(111, projection="3d")
        draw_landscape(ax, self.graph, self.pos, self.cluster_names, "landscape")
        with tempfile.TemporaryDirectory() as tmp:
            fig.savefig(os.path.join(tmp, "landscape.png"))
        plt.close(fig)


if __name__ == "__main__":
    unittest.main()
