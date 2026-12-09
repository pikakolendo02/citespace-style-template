"""Reusable plotting templates that imitate the visual style of CiteSpace maps.

Only the visual language is copied. No CiteSpace source code is used.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

TIME_CMAP = LinearSegmentedColormap.from_list(
    "cite_time",
    ["#5B2C8D", "#2F6FB5", "#29A3A3", "#6FBF73", "#D9C445", "#E8842B", "#D64545"],
)
CLUSTER_COLORS = ["#D64545", "#E8842B", "#6FBF73", "#2F6FB5", "#8E6BBE"]
FONT = "Noto Sans CJK SC"
FONT_SCALE = 1.0
NODE_SCALE = 1.0
EDGE_SCALE = 1.0


def configure_style(font_scale=1.0, node_scale=1.0, edge_scale=1.0):
    """Configure global font, node-size, and edge-width multipliers."""
    global FONT_SCALE, NODE_SCALE, EDGE_SCALE
    FONT_SCALE = float(font_scale)
    NODE_SCALE = float(node_scale)
    EDGE_SCALE = float(edge_scale)


def fs(value):
    return value * FONT_SCALE


def ns(value):
    return value * NODE_SCALE


def es(value):
    return value * EDGE_SCALE


def setup_style():
    plt.rcParams["font.sans-serif"] = [FONT, "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["axes.facecolor"] = "white"
    plt.rcParams["text.color"] = "#222222"


def time_color(year, ymin, ymax):
    if ymax == ymin:
        return TIME_CMAP(0.5)
    x = (year - ymin) / (ymax - ymin)
    return TIME_CMAP(max(0.0, min(1.0, x)))


def convex_hull(points, pad=0.04):
    pts = sorted(set(map(tuple, np.asarray(points))))
    if len(pts) < 3:
        return np.array(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = np.array(lower[:-1] + upper[:-1])
    center = hull.mean(axis=0)
    return center + (hull - center) * (1 + pad)


def smooth_closed_curve(points, iterations=3):
    pts = np.asarray(points, dtype=float)
    if len(pts) < 3:
        return pts
    for _ in range(iterations):
        new_points = []
        for p, q in zip(pts, np.roll(pts, -1, axis=0)):
            new_points.append(0.75 * p + 0.25 * q)
            new_points.append(0.25 * p + 0.75 * q)
        pts = np.asarray(new_points)
    return pts


def draw_soft_hull(ax, points, color, pad=0.08, alpha=0.08, zorder=0):
    if len(points) < 3:
        return
    hull = convex_hull(points, pad=pad)
    curve = smooth_closed_curve(hull, iterations=3)
    ax.fill(curve[:, 0], curve[:, 1], color=color, alpha=alpha, zorder=zorder)
    outer = convex_hull(points, pad=pad + 0.10)
    outer_curve = smooth_closed_curve(outer, iterations=3)
    ax.fill(outer_curve[:, 0], outer_curve[:, 1], color=color, alpha=alpha * 0.28, zorder=zorder)


def draw_gradient_arrow(ax, p1, p2, c1, c2, lw=2.0, rad=0.15, alpha=0.48,
                        zorder=2, arrow=True):
    lw = es(lw)
    p1 = np.asarray(p1, dtype=float)
    p2 = np.asarray(p2, dtype=float)
    delta = p2 - p1
    dist = np.linalg.norm(delta)
    if dist < 1e-6:
        return
    normal = np.array([-delta[1], delta[0]]) / dist
    control = (p1 + p2) / 2 + normal * dist * rad
    t = np.linspace(0, 1, 40)[:, None]
    points = (1 - t) ** 2 * p1 + 2 * (1 - t) * t * control + t ** 2 * p2
    c1_rgba = np.array(to_rgba(c1))
    c2_rgba = np.array(to_rgba(c2))
    colors = []
    for s in np.linspace(0, 1, len(points) - 1):
        rgba = (1 - s) * c1_rgba + s * c2_rgba
        colors.append((rgba[0], rgba[1], rgba[2], alpha))
    segments = np.stack([points[:-1], points[1:]], axis=1)
    collection = LineCollection(segments, colors=colors, linewidths=lw,
                                capstyle="round", zorder=zorder)
    ax.add_collection(collection)
    if arrow:
        ax.annotate("", xy=p2, xytext=points[-4],
                    arrowprops=dict(arrowstyle="-|>", color=c2, lw=lw * 0.8,
                                    alpha=alpha, mutation_scale=8), zorder=zorder + 1)


def draw_tree_rings(ax, center, history, ymin, ymax):
    if not history:
        return
    cx, cy = center
    base = 0.012 + 0.00020 * len(history) * 6
    for i, year in enumerate(history):
        radius = max(0.007, base - i * 0.0028)
        ax.add_patch(Circle((cx, cy), radius, fill=False,
                            edgecolor=time_color(year, ymin, ymax),
                            linewidth=0.45, alpha=0.62, zorder=5))


def draw_colorbar(ax, ymin, ymax):
    for i in range(100):
        x = 0.08 + 0.84 * i / 100
        ax.add_patch(Rectangle((x, 1.005), 0.009, 0.018, transform=ax.transAxes,
                               color=TIME_CMAP(i / 99), clip_on=False))
    ax.text(0.08, 1.032, str(ymin), transform=ax.transAxes, ha="left",
            va="bottom", fontsize=fs(8), color="#666666", family=FONT)
    ax.text(0.92, 1.032, str(ymax), transform=ax.transAxes, ha="right",
            va="bottom", fontsize=fs(8), color="#666666", family=FONT)


def draw_cluster_map(ax, graph, pos, cluster_names, ymin, ymax, title,
                     burst_nodes=None, central_nodes=None, color_mode="time",
                     show_node_labels=None):
    """Cluster view with soft hulls, time/cluster colors, bursts, rings and gradient links."""
    burst_nodes = set(burst_nodes or [])
    central_nodes = set(central_nodes or [])
    dense = len(graph) > 45
    hull_alpha = 0.035 if dense else 0.085
    edge_alpha = 0.035 if dense else 0.10
    node_factor = 0.78 if dense else 1.0
    global_center = np.mean(list(pos.values()), axis=0)
    cluster_color_map = {c: CLUSTER_COLORS[c] for c in cluster_names}
    if color_mode == "cluster":
        totals = {
            c: sum(graph.nodes[n].get("freq", 1) for n in graph
                   if graph.nodes[n].get("cluster") == c)
            for c in cluster_names
        }
        ranked = sorted(totals, key=totals.get, reverse=True)
        cluster_color_map = {
            c: CLUSTER_COLORS[i % len(CLUSTER_COLORS)] for i, c in enumerate(ranked)
        }

    for c, name in cluster_names.items():
        nodes = [n for n in graph if graph.nodes[n].get("cluster") == c]
        if not nodes:
            continue
        points = [pos[n] for n in nodes]
        draw_soft_hull(ax, points, cluster_color_map[c], pad=0.08, alpha=hull_alpha)
        cx, cy = np.mean(points, axis=0)
        label_x, label_y = cx, cy + 0.07
        if dense:
            hull = smooth_closed_curve(convex_hull(points, pad=0.14), iterations=3)
            label_point = hull[np.argmax(np.linalg.norm(hull - global_center, axis=1))]
            direction = label_point - np.array([cx, cy])
            norm = np.linalg.norm(direction)
            if norm > 1e-6:
                label_point = label_point + direction / norm * 0.10
            label_x, label_y = label_point
            ax.plot([cx, label_x], [cy, label_y], color=cluster_color_map[c],
                    alpha=0.35, lw=0.5, zorder=5)
        ax.text(label_x, label_y, f"#{c} {name}", color=cluster_color_map[c],
                fontsize=fs(11), fontweight="bold", ha="center", va="center",
                family=FONT, zorder=6,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.62, pad=0.6))

    for u, v, data in graph.edges(data=True):
        cu = graph.nodes[u].get("cluster", 0)
        cv = graph.nodes[v].get("cluster", 0)
        if cu == cv:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                    color="#9AA0A6", alpha=edge_alpha, lw=0.3 if dense else 0.4, zorder=1)
        else:
            draw_gradient_arrow(ax, pos[u], pos[v],
                                cluster_color_map[cu], cluster_color_map[cv],
                                lw=(0.8 + 0.25 * data.get("weight", 1)) * (0.8 if dense else 1.0),
                                rad=0.16, alpha=0.25 if dense else 0.48)

    xs, ys, sizes, colors = [], [], [], []
    for n in graph.nodes():
        xs.append(pos[n][0])
        ys.append(pos[n][1])
        sizes.append(ns((5 + 1.6 * graph.nodes[n].get("freq", 1)) * node_factor))
        if color_mode == "cluster":
            colors.append(cluster_color_map[graph.nodes[n].get("cluster", 0)])
        else:
            colors.append(time_color(graph.nodes[n].get("year", ymin), ymin, ymax))
    ax.scatter(xs, ys, s=sizes, c=colors, edgecolors="white", linewidths=0.28,
               zorder=3)

    ring_candidates = sorted(graph.nodes(), key=lambda n: graph.nodes[n].get("freq", 1),
                             reverse=True)[:8]
    for n in ring_candidates:
        history = graph.nodes[n].get("history")
        if history:
            draw_tree_rings(ax, pos[n], history, ymin, ymax)

    for n in burst_nodes:
        if n in graph:
            ax.scatter([pos[n][0]], [pos[n][1]], s=ns(88), c="#D64545",
                       alpha=0.14, edgecolors="none", zorder=4)
            ax.scatter([pos[n][0]], [pos[n][1]], s=ns(36), c="#D64545",
                       edgecolors="white", linewidths=0.45, zorder=5)
    for n in central_nodes:
        if n in graph:
            ax.scatter([pos[n][0]], [pos[n][1]], s=ns(110), facecolors="none",
                       edgecolors="#8E6BBE", linewidths=1.2, zorder=6)

    if show_node_labels is None:
        show_node_labels = len(graph) <= 18
    if show_node_labels:
        for n in graph.nodes():
            ax.text(pos[n][0], pos[n][1] - 0.035, n, fontsize=fs(7.2),
                    color="#333333", ha="center", va="top", family=FONT, zorder=7,
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.72, pad=0.25))

    ax.set_title(title, fontsize=fs(14), pad=30, family=FONT)
    ax.axis("off")
    if color_mode == "time":
        draw_colorbar(ax, ymin, ymax)


def draw_timeline(ax, keywords, cluster_names, ymin, ymax, title):
    """Timeline view: x = year, y = cluster, horizontal trajectories."""
    for c, name in cluster_names.items():
        items = [k for k in keywords if k["cluster"] == c]
        if not items:
            continue
        y = c * 2.2
        ax.axhspan(y - 0.32, y + 0.32, color=CLUSTER_COLORS[c], alpha=0.035, zorder=0)
        ax.hlines(y, ymin, ymax, color=CLUSTER_COLORS[c], alpha=0.16, lw=0.9)
        ax.text(ymin - 1.9, y, f"#{c} {name}", color=CLUSTER_COLORS[c],
                fontsize=fs(9), ha="right", va="center", family=FONT)

        top = sorted(items, key=lambda k: k["freq"], reverse=True)[:1]
        for k in items:
            end = min(ymax, k["first"] + k["span"])
            ax.plot([k["first"], end], [y, y],
                    color=time_color((k["first"] + end) / 2, ymin, ymax),
                    lw=1.3, alpha=0.78, solid_capstyle="round")
            ax.scatter([k["first"]], [y], s=ns(5 + 1.6 * k["freq"]),
                       c=[time_color(k["first"], ymin, ymax)],
                       edgecolors="white", linewidths=0.25, zorder=3)
            if k in top:
                ax.text(end + 0.15, y, k["word"], fontsize=fs(8.5),
                        color="#333333", va="center", family=FONT,
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=0.2))

    ax.set_xlim(ymin - 2.5, ymax + 3.2)
    ax.set_ylim(-0.8, (len(cluster_names) - 1) * 2.2 + 0.8)
    ax.set_xticks(range(ymin, ymax + 1))
    ax.set_yticks([])
    ax.grid(axis="x", color="#EEEEEE", lw=0.7)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#D8D8D8")
    ax.set_title(title, fontsize=fs(14), pad=30, family=FONT)
    draw_colorbar(ax, ymin, ymax)


def draw_timezone(ax, keywords, cluster_names, ymin, ymax, title):
    """Timezone view with alternating year bands, soft hulls and time-colored links."""
    for year in range(ymin, ymax + 1):
        band_color = "#FBE9E7" if year % 2 else "#F3F6FA"
        ax.axvspan(year - 0.44, year + 0.44, color=band_color, alpha=0.34, zorder=0)

    for c, name in cluster_names.items():
        items = sorted([k for k in keywords if k["cluster"] == c],
                       key=lambda k: k["first"])
        if not items:
            continue
        ys = [c * 2.2 + i * 0.13 + 0.05 * np.sin(i * 1.7 + c)
              for i in range(len(items))]
        points = [(k["first"], y) for k, y in zip(items, ys)]
        draw_soft_hull(ax, points, CLUSTER_COLORS[c], pad=0.08, alpha=0.04)

        for (k1, y1), (k2, y2) in zip(zip(items[:-1], ys[:-1]),
                                      zip(items[1:], ys[1:])):
            mid = (k1["first"] + k2["first"]) / 2
            draw_gradient_arrow(ax, (k1["first"], y1), (k2["first"], y2),
                                time_color(k1["first"], ymin, ymax),
                                time_color(k2["first"], ymin, ymax),
                                lw=0.8, rad=0.05, alpha=0.30, zorder=1, arrow=False)
        for k, y in zip(items, ys):
            ax.scatter([k["first"]], [y], s=ns(5 + 1.6 * k["freq"]),
                       c=[time_color(k["first"], ymin, ymax)],
                       edgecolors="white", linewidths=0.25, zorder=3)
            if k["freq"] >= 30:
                ax.text(k["first"] + 0.08, y + 0.05, k["word"], fontsize=fs(7.8),
                        color="#444444", va="bottom", family=FONT, zorder=4,
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.65, pad=0.15))
        ax.text(ymax + 0.4, c * 2.2 + 0.13 * (len(items) - 1) / 2,
                f"#{c} {name}", color=CLUSTER_COLORS[c], fontsize=fs(9),
                va="center", family=FONT)

    ax.set_xlim(ymin - 0.6, ymax + 3.0)
    ax.set_ylim(-0.8, (len(cluster_names) - 1) * 2.2 + 2.0)
    ax.set_xticks(range(ymin, ymax + 1))
    ax.set_yticks([])
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#D8D8D8")
    ax.set_title(title, fontsize=fs(14), pad=30, family=FONT)
    draw_colorbar(ax, ymin, ymax)


def draw_annual_production(ax, years, counts, title):
    """Annual production view with pale bars and a red trend line."""
    ax.bar(years, counts, width=0.56, color="#DCE9F7", edgecolor="none", zorder=1)
    ax.plot(years, counts, color="#D64545", lw=2.2, marker="o", markersize=5.5,
            markerfacecolor="white", markeredgewidth=1.6, zorder=3)
    for x, y in zip(years, counts):
        ax.text(x, y + max(counts) * 0.025, str(y), ha="center", va="bottom",
                fontsize=fs(8.5), color="#7A2E2E", family=FONT)
    ax.set_title(title, fontsize=fs(14), pad=12, family=FONT)
    ax.set_ylabel("发文量（篇）", family=FONT)
    ax.set_xticks(list(years))
    ax.set_ylim(0, max(counts) * 1.22)
    ax.grid(axis="y", color="#EEEEEE", lw=0.7)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#D8D8D8")
    ax.spines["bottom"].set_color("#D8D8D8")


def draw_burst(ax, bursts, ymin, ymax, title):
    """Burstness view: light blue = not appeared, dark blue = appeared, red = burst."""
    for i, k in enumerate(bursts):
        y = -i
        ax.text(ymin - 2.8, y, k["word"], ha="right", va="center",
                fontsize=fs(9), color="#222222", family=FONT)
        ax.plot([ymin, ymax], [y, y], color="#D6E4F0", lw=5,
                solid_capstyle="butt", zorder=1)
        ax.plot([k["first"], ymax], [y, y], color="#2E75B6", lw=5,
                solid_capstyle="butt", zorder=2)
        ax.plot([k["begin"], k["end"]], [y, y], color="#D64545", lw=5,
                solid_capstyle="butt", zorder=3)
        ax.text(ymax + 0.7, y, str(k["first"]), va="center", fontsize=fs(8.5), color="#444444")
        ax.text(ymax + 1.9, y, f"{k['strength']:.1f}", va="center", fontsize=fs(8.5), color="#444444")
        ax.text(ymax + 3.1, y, str(k["begin"]), va="center", fontsize=fs(8.5), color="#444444")
        ax.text(ymax + 4.3, y, str(k["end"]), va="center", fontsize=fs(8.5), color="#444444")

    ax.text(ymin - 2.8, 0.85, "Keywords", ha="right", fontsize=fs(8.5), color="#666666")
    for year in range(ymin, ymax + 1):
        ax.text(year, 0.85, str(year), ha="center", fontsize=fs(8), color="#666666")
    ax.text(ymax + 0.7, 0.85, "Year", ha="center", fontsize=fs(8.5), color="#666666")
    ax.text(ymax + 1.9, 0.85, "Strength", ha="center", fontsize=fs(8.5), color="#666666")
    ax.text(ymax + 3.1, 0.85, "Begin", ha="center", fontsize=fs(8.5), color="#666666")
    ax.text(ymax + 4.3, 0.85, "End", ha="center", fontsize=fs(8.5), color="#666666")

    ax.set_xlim(ymin - 4.2, ymax + 5.2)
    ax.set_ylim(-len(bursts) - 0.6, 1.3)
    ax.axis("off")
    ax.set_title(title, fontsize=fs(14), pad=12, family=FONT)


def draw_dual_map_overlay(ax, left_nodes, right_nodes, links, title):
    """Dual-map overlay with a cited-journal map and a citing-journal map."""
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.25, 0.45), 3.55, 4.95,
                                boxstyle="round,pad=0.02,rounding_size=0.16",
                                facecolor="#F7F9FC", edgecolor="#D8D8D8", linewidth=0.6))
    ax.add_patch(FancyBboxPatch((6.20, 0.45), 3.55, 4.95,
                                boxstyle="round,pad=0.02,rounding_size=0.16",
                                facecolor="#FCF8F5", edgecolor="#D8D8D8", linewidth=0.6))
    ax.text(2.0, 5.65, "Cited journal map", ha="center", fontsize=fs(11),
            color="#444441", family=FONT)
    ax.text(8.0, 5.65, "Citing journal map", ha="center", fontsize=fs(11),
            color="#444441", family=FONT)

    for label, x, y, size, color in left_nodes:
        ax.scatter([x], [y], s=ns(size), c=[color], edgecolors="white", linewidths=0.5, zorder=3)
        ax.text(x, y - 0.18, label, ha="center", va="top", fontsize=fs(7.5),
                color="#333333", family=FONT,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=0.2))
    for label, x, y, size, color in right_nodes:
        ax.scatter([x], [y], s=ns(size), c=[color], edgecolors="white", linewidths=0.5, zorder=3)
        ax.text(x, y - 0.18, label, ha="center", va="top", fontsize=fs(7.5),
                color="#333333", family=FONT,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=0.2))

    for src, dst, weight, color in links:
        p1 = next((n[1], n[2]) for n in left_nodes if n[0] == src)
        p2 = next((n[1], n[2]) for n in right_nodes if n[0] == dst)
        draw_gradient_arrow(ax, p1, p2, color, color, lw=1.0 + weight * 0.35,
                            rad=-0.22, alpha=0.42, zorder=2)
    ax.set_title(title, fontsize=fs(14), pad=12, family=FONT)


def draw_cluster_dependency(ax, graph, pos, cluster_names, ymin, ymax, title,
                            dependency_edges=None):
    """Cluster dependency view with thick arrows between cluster centroids."""
    dependency_edges = dependency_edges or []
    centroids = {}
    for c, name in cluster_names.items():
        nodes = [n for n in graph if graph.nodes[n].get("cluster") == c]
        if not nodes:
            continue
        points = [pos[n] for n in nodes]
        draw_soft_hull(ax, points, CLUSTER_COLORS[c], pad=0.08, alpha=0.08)
        centroids[c] = np.mean(points, axis=0)
        ax.text(centroids[c][0], centroids[c][1] + 0.07, f"#{c} {name}",
                color=CLUSTER_COLORS[c], fontsize=fs(10), fontweight="bold",
                ha="center", va="center", family=FONT, zorder=6,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.55, pad=0.5))

    for u, v, data in graph.edges(data=True):
        cu = graph.nodes[u].get("cluster", 0)
        cv = graph.nodes[v].get("cluster", 0)
        if cu == cv:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                    color="#9AA0A6", alpha=0.10, lw=0.4, zorder=1)

    for src, dst, weight in dependency_edges:
        if src in centroids and dst in centroids:
            draw_gradient_arrow(ax, centroids[src], centroids[dst],
                                CLUSTER_COLORS[src], CLUSTER_COLORS[dst],
                                lw=2.0 + weight * 0.8, rad=0.28, alpha=0.62, zorder=4)

    xs, ys, sizes, colors = [], [], [], []
    for n in graph.nodes():
        xs.append(pos[n][0])
        ys.append(pos[n][1])
        sizes.append(ns(5 + 1.6 * graph.nodes[n].get("freq", 1)))
        colors.append(CLUSTER_COLORS[graph.nodes[n].get("cluster", 0)])
    ax.scatter(xs, ys, s=sizes, c=colors, edgecolors="white", linewidths=0.28, zorder=3)
    ax.set_title(title, fontsize=fs(14), pad=30, family=FONT)
    ax.axis("off")
    draw_colorbar(ax, ymin, ymax)


def draw_landscape(ax, graph, pos, cluster_names, title):
    """3D density landscape built from node positions and frequencies."""
    nodes = list(graph.nodes())
    coords = np.array([pos[n] for n in nodes])
    weights = np.array([np.sqrt(graph.nodes[n].get("freq", 1)) for n in nodes])
    xmin, ymin = coords.min(axis=0) - 0.35
    xmax, ymax = coords.max(axis=0) + 0.35
    gx = np.linspace(xmin, xmax, 80)
    gy = np.linspace(ymin, ymax, 80)
    X, Y = np.meshgrid(gx, gy)
    Z = np.zeros_like(X)
    sigma = max(xmax - xmin, ymax - ymin) * 0.075
    for (x, y), w in zip(coords, weights):
        Z += w * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * sigma ** 2))
    Z /= max(Z.max(), 1e-9)
    ax.plot_surface(X, Y, Z, cmap="viridis", linewidth=0, antialiased=True, alpha=0.94)
    for c, name in cluster_names.items():
        cluster_nodes = [n for n in graph if graph.nodes[n].get("cluster") == c]
        if not cluster_nodes:
            continue
        cx, cy = np.mean([pos[n] for n in cluster_nodes], axis=0)
        ax.text(cx, cy, 1.03, f"#{c} {name}", color=CLUSTER_COLORS[c],
                fontsize=fs(9), ha="center", family=FONT)
    ax.set_title(title, fontsize=fs(14), pad=12, family=FONT)
    ax.view_init(elev=38, azim=-58)
    ax.set_axis_off()


def draw_circular_view(ax, graph, pos, cluster_names, title):
    """Circular cluster layout with radial cluster labels."""
    n_clusters = len(cluster_names)
    centers = {}
    for i, c in enumerate(cluster_names):
        angle = 2 * np.pi * i / n_clusters - np.pi / 2
        centers[c] = np.array([2.7 * np.cos(angle), 2.7 * np.sin(angle)])

    new_pos = {}
    for c in cluster_names:
        nodes = [n for n in graph if graph.nodes[n].get("cluster") == c]
        if not nodes:
            continue
        centroid = np.mean([pos[n] for n in nodes], axis=0)
        for n in nodes:
            new_pos[n] = centers[c] + 0.42 * (pos[n] - centroid)
        draw_soft_hull(ax, [new_pos[n] for n in nodes], CLUSTER_COLORS[c],
                       pad=0.10, alpha=0.08)
        label_pos = centers[c] * 1.32
        ax.text(label_pos[0], label_pos[1], f"#{c} {cluster_names[c]}",
                color=CLUSTER_COLORS[c], fontsize=fs(10), fontweight="bold",
                ha="center", va="center", family=FONT)

    for u, v, data in graph.edges(data=True):
        cu = graph.nodes[u].get("cluster", 0)
        cv = graph.nodes[v].get("cluster", 0)
        if cu == cv:
            ax.plot([new_pos[u][0], new_pos[v][0]], [new_pos[u][1], new_pos[v][1]],
                    color="#9AA0A6", alpha=0.12, lw=0.45, zorder=1)
        else:
            draw_gradient_arrow(ax, new_pos[u], new_pos[v],
                                CLUSTER_COLORS[cu], CLUSTER_COLORS[cv],
                                lw=0.9 + 0.25 * data.get("weight", 1),
                                rad=0.22, alpha=0.35, zorder=2)

    xs, ys, sizes, colors = [], [], [], []
    for n in graph.nodes():
        xs.append(new_pos[n][0])
        ys.append(new_pos[n][1])
        sizes.append(ns(5 + 1.6 * graph.nodes[n].get("freq", 1)))
        colors.append(CLUSTER_COLORS[graph.nodes[n].get("cluster", 0)])
    ax.scatter(xs, ys, s=sizes, c=colors, edgecolors="white", linewidths=0.28, zorder=3)
    ax.set_title(title, fontsize=fs(14), pad=12, family=FONT)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_citation_context(ax, contexts, cited_work, title):
    """Citation-context network with relation-colored links."""
    relation_colors = {"support": "#54A24B", "contrast": "#D64545", "mention": "#888780"}
    ax.set_xlim(-1.8, 5.2)
    ax.set_ylim(-3.2, 3.2)
    ax.axis("off")
    ax.scatter([0], [0], s=ns(260), c="#2F6FB5", edgecolors="white", linewidths=1.0, zorder=4)
    ax.text(0, -0.32, cited_work, ha="center", va="top", fontsize=fs(9),
            color="#0C447C", family=FONT,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=0.3))

    for i, item in enumerate(contexts):
        y = 2.4 - i * (4.8 / max(1, len(contexts) - 1))
        color = relation_colors.get(item["relation"], "#888780")
        draw_gradient_arrow(ax, (0.18, 0), (3.0, y), "#2F6FB5", color,
                            lw=1.4, rad=0.12, alpha=0.62, zorder=2)
        ax.scatter([3.2], [y], s=ns(90), c=[color], edgecolors="white", linewidths=0.6, zorder=4)
        ax.text(3.45, y, item["citing"], va="center", fontsize=fs(8.5),
                color="#333333", family=FONT)
        ax.text(1.55, (y + 0) / 2 + 0.12, item["relation"], ha="center",
                fontsize=fs(7.5), color=color, family=FONT,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.2))

    handles = [plt.Line2D([], [], marker="o", linestyle="", color=color,
                          markerfacecolor=color, markersize=7, label=label)
               for label, color in relation_colors.items()]
    ax.legend(handles=handles, loc="lower left", frameon=False, fontsize=fs(8), ncol=3)
    ax.set_title(title, fontsize=fs(14), pad=12, family=FONT)


def draw_structural_variation(ax, graph, pos, cluster_names, ymin, ymax, title,
                              boundary_nodes=None, critical_path=None):
    """Structural variation view with red boundary-spanning stars and a critical path."""
    boundary_nodes = boundary_nodes or []
    critical_path = critical_path or []
    draw_cluster_map(ax, graph, pos, cluster_names, ymin, ymax, title,
                     color_mode="cluster", show_node_labels=False)
    for n in boundary_nodes:
        if n in graph:
            ax.scatter([pos[n][0]], [pos[n][1]], s=ns(190), marker="*", c="#D64545",
                       edgecolors="white", linewidths=0.6, zorder=9)
    for u, v in zip(critical_path[:-1], critical_path[1:]):
        if u in graph and v in graph:
            draw_gradient_arrow(ax, pos[u], pos[v], "#D64545", "#D64545",
                                lw=2.4, rad=0.18, alpha=0.85, zorder=8)
