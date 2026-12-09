"""Render dummy-data examples with the CiteSpace-style templates."""

import html
import os
import random

import matplotlib.pyplot as plt
import networkx as nx

from citespace_style import (
    CLUSTER_COLORS,
    draw_annual_production,
    draw_burst,
    draw_circular_view,
    draw_citation_context,
    draw_cluster_dependency,
    draw_cluster_map,
    draw_dual_map_overlay,
    draw_landscape,
    draw_structural_variation,
    draw_timezone,
    draw_timeline,
    setup_style,
)

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

YMIN, YMAX = 2013, 2022
CLUSTER_NAMES = {0: "数字治理", 1: "人工智能", 2: "科研评价", 3: "数据科学", 4: "公共管理"}

KEYWORDS = [
    {"word": "数字治理", "cluster": 0, "freq": 42, "first": 2013, "span": 7, "begin": None, "end": None, "strength": None},
    {"word": "电子政务", "cluster": 0, "freq": 35, "first": 2013, "span": 6, "begin": None, "end": None, "strength": None},
    {"word": "公共服务", "cluster": 0, "freq": 22, "first": 2014, "span": 5, "begin": None, "end": None, "strength": None},
    {"word": "数据共享", "cluster": 0, "freq": 28, "first": 2015, "span": 6, "begin": 2015, "end": 2018, "strength": 4.1},
    {"word": "政府数据", "cluster": 0, "freq": 25, "first": 2016, "span": 5, "begin": None, "end": None, "strength": None},
    {"word": "智慧城市", "cluster": 0, "freq": 19, "first": 2017, "span": 5, "begin": None, "end": None, "strength": None},
    {"word": "人工智能", "cluster": 1, "freq": 55, "first": 2015, "span": 8, "begin": 2015, "end": 2019, "strength": 6.2},
    {"word": "机器学习", "cluster": 1, "freq": 33, "first": 2017, "span": 6, "begin": None, "end": None, "strength": None},
    {"word": "深度学习", "cluster": 1, "freq": 31, "first": 2018, "span": 5, "begin": 2018, "end": 2022, "strength": 4.9},
    {"word": "算法治理", "cluster": 1, "freq": 20, "first": 2019, "span": 4, "begin": 2019, "end": 2022, "strength": 3.7},
    {"word": "可解释性", "cluster": 1, "freq": 15, "first": 2020, "span": 3, "begin": None, "end": None, "strength": None},
    {"word": "大模型", "cluster": 1, "freq": 26, "first": 2021, "span": 2, "begin": 2021, "end": 2022, "strength": 8.6},
    {"word": "科研评价", "cluster": 2, "freq": 30, "first": 2014, "span": 7, "begin": None, "end": None, "strength": None},
    {"word": "文献计量", "cluster": 2, "freq": 27, "first": 2016, "span": 6, "begin": None, "end": None, "strength": None},
    {"word": "可视化分析", "cluster": 2, "freq": 21, "first": 2016, "span": 5, "begin": None, "end": None, "strength": None},
    {"word": "知识图谱", "cluster": 2, "freq": 36, "first": 2017, "span": 6, "begin": 2017, "end": 2021, "strength": 5.4},
    {"word": "共词分析", "cluster": 2, "freq": 18, "first": 2018, "span": 4, "begin": None, "end": None, "strength": None},
    {"word": "科学计量", "cluster": 2, "freq": 16, "first": 2019, "span": 4, "begin": None, "end": None, "strength": None},
    {"word": "数据挖掘", "cluster": 3, "freq": 32, "first": 2015, "span": 6, "begin": None, "end": None, "strength": None},
    {"word": "数据可视化", "cluster": 3, "freq": 24, "first": 2016, "span": 5, "begin": None, "end": None, "strength": None},
    {"word": "统计学习", "cluster": 3, "freq": 18, "first": 2018, "span": 4, "begin": None, "end": None, "strength": None},
    {"word": "政府治理", "cluster": 4, "freq": 29, "first": 2014, "span": 7, "begin": None, "end": None, "strength": None},
    {"word": "公共政策", "cluster": 4, "freq": 23, "first": 2016, "span": 6, "begin": None, "end": None, "strength": None},
    {"word": "社会治理", "cluster": 4, "freq": 17, "first": 2019, "span": 3, "begin": None, "end": None, "strength": None},
]

def make_minor_keywords():
    rng = random.Random(17)
    items = []
    for c, name in CLUSTER_NAMES.items():
        for i in range(22):
            first = rng.randint(YMIN, YMAX - 1)
            items.append({
                "word": f"{name}-{i + 1:02d}",
                "cluster": c,
                "freq": rng.randint(3, 14),
                "first": first,
                "span": rng.randint(1, YMAX - first),
                "begin": None,
                "end": None,
                "strength": None,
            })
    return items


ALL_KEYWORDS = KEYWORDS + make_minor_keywords()

BRIDGES = [
    ("数字治理", "人工智能", 5), ("公共服务", "人工智能", 3),
    ("知识图谱", "人工智能", 7), ("文献计量", "数字治理", 3),
    ("机器学习", "共词分析", 4), ("大模型", "知识图谱", 3),
    ("数据挖掘", "机器学习", 4), ("政府治理", "数字治理", 4),
    ("公共政策", "公共服务", 3),
]


def build_graph():
    rng = random.Random(23)
    g = nx.Graph()
    for k in ALL_KEYWORDS:
        end = min(YMAX, k["first"] + max(1, k["span"]))
        history = list(range(k["first"], end + 1, 2))
        if len(history) > 6:
            history = history[:6]
        g.add_node(k["word"], cluster=k["cluster"], freq=k["freq"], year=k["first"],
                   history=history if k["freq"] >= 20 else None)

    for c in CLUSTER_NAMES:
        main_words = [k["word"] for k in KEYWORDS if k["cluster"] == c]
        minor_words = [k["word"] for k in ALL_KEYWORDS
                       if k["cluster"] == c and k["word"] not in main_words]
        for a, b in zip(main_words[:-1], main_words[1:]):
            g.add_edge(a, b, weight=6)
        g.add_edge(main_words[0], main_words[-1], weight=3)
        for m in minor_words:
            g.add_edge(m, rng.choice(main_words), weight=rng.randint(1, 4))
            if rng.random() < 0.45:
                m2 = rng.choice(minor_words)
                if m2 != m:
                    g.add_edge(m, m2, weight=rng.randint(1, 3))
    for a, b, w in BRIDGES:
        g.add_edge(a, b, weight=w)
    return g


ANNUAL_YEARS = list(range(YMIN, YMAX + 1))
ANNUAL_COUNTS = [93, 110, 101, 65, 74, 57, 52, 44, 40, 30]

AUTHOR_ITEMS = [
    ("陈超美", 0, 38, 2013), ("Leydesdorff", 0, 30, 2014), ("Small", 0, 22, 2015),
    ("van Eck", 1, 34, 2015), ("Waltman", 1, 31, 2016), ("Aria", 1, 25, 2017),
    ("Newman", 2, 26, 2016), ("Börner", 2, 24, 2017), ("Callon", 2, 20, 2014),
]
AUTHOR_EDGES = [
    ("陈超美", "Leydesdorff", 8), ("陈超美", "Small", 5), ("Leydesdorff", "Small", 4),
    ("van Eck", "Waltman", 10), ("van Eck", "Aria", 7), ("Waltman", "Aria", 6),
    ("Newman", "Börner", 7), ("Newman", "Callon", 5), ("Börner", "Callon", 4),
    ("陈超美", "van Eck", 4), ("Small", "Newman", 3), ("Aria", "Börner", 3),
]

INSTITUTION_ITEMS = [
    ("清华大学", 0, 36, 2013), ("北京大学", 0, 30, 2013), ("中国人民大学", 0, 24, 2015),
    ("浙江大学", 1, 32, 2014), ("复旦大学", 1, 28, 2015), ("南京大学", 1, 22, 2016),
    ("武汉大学", 2, 30, 2014), ("中山大学", 2, 24, 2017), ("同济大学", 2, 20, 2018),
]
INSTITUTION_EDGES = [
    ("清华大学", "北京大学", 10), ("清华大学", "中国人民大学", 7), ("北京大学", "中国人民大学", 6),
    ("浙江大学", "复旦大学", 9), ("浙江大学", "南京大学", 7), ("复旦大学", "南京大学", 5),
    ("武汉大学", "中山大学", 8), ("武汉大学", "同济大学", 5), ("中山大学", "同济大学", 4),
    ("清华大学", "浙江大学", 6), ("北京大学", "武汉大学", 5), ("复旦大学", "同济大学", 4),
]

REFERENCE_ITEMS = [
    ("Chen 2006", 0, 48, 2013), ("Callon 1991", 0, 36, 2013), ("Small 1973", 0, 30, 2014),
    ("van Eck 2010", 1, 44, 2015), ("Waltman 2014", 1, 35, 2016), ("Aria 2017", 1, 40, 2017),
    ("Newman 2004", 2, 28, 2015), ("Börner 2005", 2, 25, 2016), ("Chen 2014", 2, 30, 2018),
]
REFERENCE_EDGES = [
    ("Chen 2006", "Callon 1991", 9), ("Chen 2006", "Small 1973", 7), ("Callon 1991", "Small 1973", 5),
    ("van Eck 2010", "Waltman 2014", 11), ("van Eck 2010", "Aria 2017", 8), ("Waltman 2014", "Aria 2017", 7),
    ("Newman 2004", "Börner 2005", 7), ("Newman 2004", "Chen 2014", 6), ("Börner 2005", "Chen 2014", 5),
    ("Callon 1991", "van Eck 2010", 5), ("Small 1973", "Newman 2004", 4), ("Aria 2017", "Chen 2014", 4),
]

CITED_AUTHOR_ITEMS = [
    ("Chen C", 0, 50, 2013), ("Leydesdorff L", 0, 42, 2014), ("Small H", 0, 30, 2015), ("Callon M", 0, 35, 2013),
    ("van Eck NJ", 1, 45, 2015), ("Waltman L", 1, 40, 2016), ("Aria M", 1, 38, 2017),
    ("Newman MEJ", 2, 32, 2015), ("Börner K", 2, 28, 2016), ("Chen H", 2, 25, 2018),
]
CITED_AUTHOR_EDGES = [
    ("Chen C", "Leydesdorff L", 10), ("Chen C", "Callon M", 8), ("Leydesdorff L", "Small H", 6),
    ("van Eck NJ", "Waltman L", 11), ("van Eck NJ", "Aria M", 9), ("Waltman L", "Aria M", 7),
    ("Newman MEJ", "Börner K", 8), ("Newman MEJ", "Chen H", 6), ("Börner K", "Chen H", 5),
    ("Callon M", "van Eck NJ", 5), ("Small H", "Newman MEJ", 4), ("Aria M", "Chen H", 4),
]

JOURNAL_ITEMS = [
    ("JASIST", 0, 60, 2013), ("Scientometrics", 0, 52, 2014), ("J Informetr", 0, 45, 2016),
    ("Res Policy", 1, 48, 2015), ("Sci Public Policy", 1, 35, 2017), ("Technol Forecast", 1, 40, 2018),
    ("IEEE TVCG", 2, 42, 2016), ("Inf Visualization", 2, 30, 2019),
]
JOURNAL_EDGES = [
    ("JASIST", "Scientometrics", 12), ("JASIST", "J Informetr", 10), ("Scientometrics", "J Informetr", 8),
    ("Res Policy", "Sci Public Policy", 9), ("Res Policy", "Technol Forecast", 8), ("Sci Public Policy", "Technol Forecast", 6),
    ("IEEE TVCG", "Inf Visualization", 9), ("JASIST", "Res Policy", 5),
    ("Scientometrics", "IEEE TVCG", 5), ("J Informetr", "Inf Visualization", 4),
]

COUNTRY_ITEMS = [
    ("中国", 0, 80, 2013), ("日本", 0, 46, 2015), ("韩国", 0, 35, 2016), ("澳大利亚", 0, 30, 2017),
    ("英国", 1, 55, 2013), ("德国", 1, 50, 2014), ("法国", 1, 42, 2015), ("荷兰", 1, 38, 2015),
    ("美国", 2, 75, 2013), ("加拿大", 2, 40, 2016),
]
COUNTRY_EDGES = [
    ("中国", "日本", 9), ("中国", "韩国", 8), ("日本", "澳大利亚", 6), ("韩国", "澳大利亚", 4),
    ("英国", "德国", 10), ("英国", "法国", 8), ("德国", "荷兰", 7), ("法国", "荷兰", 5),
    ("美国", "加拿大", 9), ("中国", "美国", 7), ("英国", "美国", 6), ("德国", "中国", 5),
]

COUPLING_ITEMS = [
    ("Doc A 2020", 0, 30, 2020), ("Doc B 2021", 0, 28, 2021), ("Doc C 2019", 0, 25, 2019),
    ("Doc D 2022", 1, 26, 2022), ("Doc E 2020", 1, 24, 2020), ("Doc F 2021", 1, 22, 2021),
    ("Doc G 2018", 2, 20, 2018), ("Doc H 2023", 2, 18, 2023),
]
COUPLING_EDGES = [
    ("Doc A 2020", "Doc B 2021", 9), ("Doc A 2020", "Doc C 2019", 7), ("Doc B 2021", "Doc C 2019", 6),
    ("Doc D 2022", "Doc E 2020", 8), ("Doc D 2022", "Doc F 2021", 7), ("Doc E 2020", "Doc F 2021", 6),
    ("Doc G 2018", "Doc H 2023", 6), ("Doc A 2020", "Doc D 2022", 4),
    ("Doc C 2019", "Doc G 2018", 4), ("Doc F 2021", "Doc H 2023", 3),
]

DUAL_LEFT = [
    ("JASIST", 1.2, 4.4, 150, "#D64545"), ("Scientometrics", 2.6, 3.5, 120, "#E8842B"),
    ("J Informetr", 1.4, 2.3, 100, "#6FBF73"), ("Res Policy", 2.8, 1.3, 90, "#2F6FB5"),
]
DUAL_RIGHT = [
    ("Technol Forecast", 7.2, 4.3, 130, "#D64545"), ("Sci Public Policy", 8.7, 3.4, 100, "#E8842B"),
    ("Res Policy", 7.4, 2.1, 110, "#6FBF73"), ("JASIST", 8.8, 1.1, 95, "#2F6FB5"),
]
DUAL_LINKS = [
    ("JASIST", "JASIST", 6, "#D64545"), ("Scientometrics", "Sci Public Policy", 5, "#E8842B"),
    ("J Informetr", "Res Policy", 4, "#6FBF73"), ("Res Policy", "Technol Forecast", 5, "#2F6FB5"),
    ("JASIST", "Technol Forecast", 3, "#8E6BBE"),
]

CITATION_CONTEXTS = [
    {"citing": "Paper A", "relation": "support"},
    {"citing": "Paper B", "relation": "contrast"},
    {"citing": "Paper C", "relation": "mention"},
    {"citing": "Paper D", "relation": "support"},
    {"citing": "Paper E", "relation": "contrast"},
]


def build_network(items, edges):
    g = nx.Graph()
    for name, cluster, freq, year in items:
        history = [year, min(YMAX, year + 2), min(YMAX, year + 4)]
        g.add_node(name, cluster=cluster, freq=freq, year=year, history=history)
    for a, b, weight in edges:
        g.add_edge(a, b, weight=weight)
    return g


def render_network(g, cluster_names, title, filename, seed=5, burst_nodes=None):
    pos = nx.spring_layout(g, seed=seed, k=0.58, iterations=160)
    central_nodes = []
    for c in cluster_names:
        nodes = [n for n in g if g.nodes[n].get("cluster") == c]
        if nodes:
            central_nodes.append(max(nodes, key=lambda n: g.nodes[n].get("freq", 1)))
    fig, ax = plt.subplots(figsize=(10.5, 7.0))
    draw_cluster_map(ax, g, pos, cluster_names, YMIN, YMAX, title,
                     burst_nodes=burst_nodes or [], central_nodes=central_nodes,
                     color_mode="cluster")
    return save(fig, filename)


def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def write_html(images):
    keyword_captions = [
        ("cluster_map.png", "聚类视图（时间配色）：柔边聚类云、小节点、#编号标签、红点突现、紫环高中心性、顶部年代色条。"),
        ("cluster_map_cluster_color.png", "聚类视图（聚类配色）：每个聚类使用独立颜色，最大聚类自动映射为红色，对应 CiteSpace 的 cluster-based rainbow 模式。"),
        ("timeline.png", "时间线视图：横轴年份、纵轴聚类，节点位于首次出现年份，线段表示持续区间，背景加入密集小节点。"),
        ("timezone.png", "时区视图：按年份分列，淡粉色年份带，连线颜色随年份由蓝转红。"),
        ("burst.png", "突现词视图：浅蓝为未出现，深蓝为已出现，红色为突现区间，右侧列出 Year / Strength / Begin / End。"),
    ]
    network_captions = [
        ("annual_production.png", "年发文量：浅蓝柱表示年度发文量，红线表示变化趋势，节点上方标出具体数值。"),
        ("author_cooccurrence.png", "作者共现图谱：节点为作者，边为共同发文关系，节点大小表示发文量。"),
        ("institution_cooccurrence.png", "机构共现图谱：节点为机构，边为合作发文关系，节点大小表示机构发文量。"),
        ("reference_cocitation.png", "文献共被引图谱：节点为参考文献，边表示两篇文献被同一批论文共同引用。"),
        ("author_cocitation.png", "作者共被引图谱：节点为被引作者，边表示两个作者经常被同一批论文共同引用。"),
        ("journal_cocitation.png", "期刊共被引图谱：节点为被引期刊，边表示两个期刊经常被同一批论文共同引用。"),
    ]
    extended_captions = [
        ("country_collaboration.png", "国家合作网络：节点为国家，边表示国际合作发文关系。"),
        ("bibliographic_coupling.png", "文献耦合图谱：节点为论文，边表示两篇论文共享参考文献。"),
        ("dual_map_overlay.png", "双图叠加：左侧为被引期刊图，右侧为施引期刊图，中间弧线表示期刊间的引用流动。"),
        ("cluster_dependency.png", "聚类依赖图：用粗箭头表示聚类之间的依赖和演化方向。"),
        ("landscape.png", "景观视图：用三维密度曲面表现知识聚类的地形与峰值。"),
        ("circular_view.png", "环形视图：把聚类沿圆周排布，突出聚类间关系。"),
        ("citation_context.png", "引文上下文：用绿色、红色、灰色区分支持、反对和提及关系。"),
        ("structural_variation.png", "结构性变异分析：红色星号标记跨聚类边界节点，红线标出关键路径。"),
    ]
    realdata_captions = [
        ("openalex_balanced.png", "OpenAlex 真实文献压测：默认字号与节点大小，70 个关键词、661 条共现边。"),
        ("openalex_dense.png", "OpenAlex 真实文献压测：缩小字号、节点和连线，适合高密度网络。"),
        ("openalex_presentation.png", "OpenAlex 真实文献压测：放大字号、节点和连线，适合汇报展示。"),
        ("openalex_science_mapping.png", "OpenAlex 专题：science mapping，50 个关键词。"),
        ("openalex_bibliometrics.png", "OpenAlex 专题：bibliometrics，50 个关键词。"),
        ("openalex_research_evaluation.png", "OpenAlex 专题：research evaluation，50 个关键词。"),
        ("openalex_knowledge_graph.png", "OpenAlex 专题：knowledge graph，50 个关键词。"),
        ("openalex_annual_production.png", "OpenAlex 真实数据年发文量：2010–2025 年趋势。"),
        ("openalex_timeline.png", "OpenAlex 真实数据关键词时间线。"),
        ("openalex_timezone.png", "OpenAlex 真实数据关键词时区图。"),
    ]
    realdata_captions = [
        item for item in realdata_captions
        if os.path.exists(os.path.join(FIG_DIR, item[0]))
    ]

    def make_cards(items):
        return "\n".join(
            f'''      <article class="card">
        <img src="figures/{html.escape(name)}" alt="{html.escape(caption)}">
        <div class="caption">{html.escape(caption)}</div>
      </article>''' for name, caption in items
        )

    keyword_cards = make_cards(keyword_captions)
    network_cards = make_cards(network_captions)
    extended_cards = make_cards(extended_captions)
    realdata_cards = make_cards(realdata_captions) if realdata_captions else ""
    realdata_section = f'''
  <h2>真实数据压测（OpenAlex）</h2>
  <div class="grid">
{realdata_cards}
  </div>''' if realdata_captions else ""
    page = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CiteSpace 风格模板（模拟数据）</title>
<style>
  :root {{ color-scheme: light; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 32px 28px 56px; background: #FFFFFF; color: #222222;
         font-family: "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; line-height: 1.6; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; }}
  h1 {{ font-size: 22px; font-weight: 500; margin: 0 0 8px; }}
  h2 {{ font-size: 16px; font-weight: 500; margin: 30px 0 10px; }}
  p.note {{ color: #5F5E5A; font-size: 13px; margin: 0 0 22px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 20px; }}
  .card {{ border: 0.5px solid #D8D8D8; border-radius: 12px; padding: 14px; background: #FFFFFF; }}
  .card img {{ width: 100%; height: auto; display: block; border-radius: 6px; background: #FFFFFF; }}
  .caption {{ margin-top: 10px; font-size: 13px; color: #5F5E5A; }}
  ul {{ font-size: 13px; color: #444441; padding-left: 20px; }}
  code {{ font-family: "Sarasa Mono SC", monospace; font-size: 12px; color: #185FA5; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>CiteSpace 风格模板（模拟数据）</h1>
  <p class="note">参考 CiteSpace 官方 gallery 与公开论文中的成品图，复刻其视觉编码；未使用 CiteSpace 源码。数据均为人工构造，仅用于版式示意。</p>
  <h2>关键词与主题演化</h2>
  <div class="grid">
{keyword_cards}
  </div>
  <h2>作者、机构与引文网络</h2>
  <div class="grid">
{network_cards}
  </div>
  <h2>扩展视图</h2>
  <div class="grid">
{extended_cards}
  </div>
{realdata_section}
  <h2>抄过来的视觉规则</h2>
  <ul>
    <li>白底、无坐标轴、节点为小圆点；节点越大表示频次或被引越高。</li>
    <li>支持两种配色：时间配色按紫蓝 → 青绿 → 黄橙 → 红渐变并配年代色条；聚类配色按聚类分配彩虹色。</li>
    <li>聚类用多层柔边半透明区域勾勒，标签写作 <code>#编号 聚类名</code>，颜色与聚类一致。</li>
    <li>突现节点用红色实心点和淡红光晕；高中介中心性节点加紫色外环；持续活动节点可叠加时间色树轮环。</li>
    <li>跨聚类连线改为渐变弧形粗箭头；时间线与时区加入密集小节点、淡背景带和柔边聚类云。</li>
    <li>突现词视图用浅蓝 / 深蓝 / 红三段表示未出现 / 已出现 / 突现，并列出 Year、Strength、Begin、End。</li>
    <li>作者共现、机构共现、文献共被引、作者共被引、期刊共被引复用同一套聚类模板，只改变节点语义与边的定义。</li>
  </ul>
</div>
</body>
</html>
'''
    path = os.path.join(HERE, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return path


def main():
    setup_style()
    g = build_graph()
    pos = nx.spring_layout(g, seed=11, k=0.45, iterations=180)
    burst_nodes = [k["word"] for k in KEYWORDS if k["begin"] is not None]
    central_nodes = ["人工智能", "数字治理", "知识图谱"]
    bursts = [k for k in KEYWORDS if k["begin"] is not None]

    fig, ax = plt.subplots(figsize=(11, 7.5))
    draw_cluster_map(ax, g, pos, CLUSTER_NAMES, YMIN, YMAX,
                     "关键词共现聚类图谱（时间配色）",
                     burst_nodes=burst_nodes, central_nodes=central_nodes,
                     color_mode="time")
    cluster_map = save(fig, "cluster_map.png")

    fig, ax = plt.subplots(figsize=(11, 7.5))
    draw_cluster_map(ax, g, pos, CLUSTER_NAMES, YMIN, YMAX,
                     "关键词共现聚类图谱（聚类配色）",
                     burst_nodes=burst_nodes, central_nodes=central_nodes,
                     color_mode="cluster")
    cluster_map_cluster = save(fig, "cluster_map_cluster_color.png")

    fig, ax = plt.subplots(figsize=(11, 5.6))
    draw_timeline(ax, ALL_KEYWORDS, CLUSTER_NAMES, YMIN, YMAX,
                  "关键词时间线（CiteSpace 风格模板）")
    timeline = save(fig, "timeline.png")

    fig, ax = plt.subplots(figsize=(11, 5.6))
    draw_timezone(ax, ALL_KEYWORDS, CLUSTER_NAMES, YMIN, YMAX,
                  "关键词时区图（CiteSpace 风格模板）")
    timezone = save(fig, "timezone.png")

    fig, ax = plt.subplots(figsize=(11, 4.8))
    draw_burst(ax, bursts, YMIN, YMAX, "突现关键词（CiteSpace 风格模板）")
    burst = save(fig, "burst.png")

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    draw_annual_production(ax, ANNUAL_YEARS, ANNUAL_COUNTS, "年发文量（CiteSpace 风格模板）")
    annual = save(fig, "annual_production.png")

    author_graph = build_network(AUTHOR_ITEMS, AUTHOR_EDGES)
    author = render_network(author_graph, {0: "科学计量", 1: "信息可视化", 2: "网络分析"},
                            "作者共现图谱（CiteSpace 风格模板）", "author_cooccurrence.png", seed=7)

    institution_graph = build_network(INSTITUTION_ITEMS, INSTITUTION_EDGES)
    institution = render_network(institution_graph, {0: "华北", 1: "华东", 2: "中南"},
                                 "机构共现图谱（CiteSpace 风格模板）", "institution_cooccurrence.png", seed=9)

    reference_graph = build_network(REFERENCE_ITEMS, REFERENCE_EDGES)
    reference = render_network(reference_graph, {0: "共引理论", 1: "科学计量", 2: "可视化方法"},
                               "文献共被引图谱（CiteSpace 风格模板）", "reference_cocitation.png",
                               seed=11, burst_nodes=["Chen 2006", "van Eck 2010"])

    cited_author_graph = build_network(CITED_AUTHOR_ITEMS, CITED_AUTHOR_EDGES)
    cited_author = render_network(cited_author_graph, {0: "科学计量", 1: "信息科学", 2: "网络科学"},
                                  "作者共被引图谱（CiteSpace 风格模板）", "author_cocitation.png",
                                  seed=13, burst_nodes=["Chen C", "van Eck NJ"])

    journal_graph = build_network(JOURNAL_ITEMS, JOURNAL_EDGES)
    journal = render_network(journal_graph, {0: "信息科学", 1: "科学学", 2: "可视化"},
                             "期刊共被引图谱（CiteSpace 风格模板）", "journal_cocitation.png",
                             seed=15, burst_nodes=["JASIST", "Res Policy"])

    country_graph = build_network(COUNTRY_ITEMS, COUNTRY_EDGES)
    country = render_network(country_graph, {0: "亚太", 1: "欧洲", 2: "北美"},
                             "国家合作网络（CiteSpace 风格模板）", "country_collaboration.png", seed=17)

    coupling_graph = build_network(COUPLING_ITEMS, COUPLING_EDGES)
    coupling = render_network(coupling_graph, {0: "主题 A", 1: "主题 B", 2: "主题 C"},
                              "文献耦合图谱（CiteSpace 风格模板）", "bibliographic_coupling.png", seed=19)

    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    draw_dual_map_overlay(ax, DUAL_LEFT, DUAL_RIGHT, DUAL_LINKS,
                          "双图叠加（CiteSpace 风格模板）")
    dual_map = save(fig, "dual_map_overlay.png")

    fig, ax = plt.subplots(figsize=(10.5, 7.0))
    draw_cluster_dependency(ax, g, pos, CLUSTER_NAMES, YMIN, YMAX,
                            "聚类依赖图（CiteSpace 风格模板）",
                            dependency_edges=[(0, 1, 5), (1, 2, 4), (2, 3, 3), (3, 4, 2), (0, 4, 3)])
    cluster_dependency = save(fig, "cluster_dependency.png")

    fig = plt.figure(figsize=(10.5, 7.0))
    ax = fig.add_subplot(111, projection="3d")
    draw_landscape(ax, g, pos, CLUSTER_NAMES, "景观视图（CiteSpace 风格模板）")
    landscape = save(fig, "landscape.png")

    fig, ax = plt.subplots(figsize=(10.5, 7.0))
    draw_circular_view(ax, g, pos, CLUSTER_NAMES, "环形视图（CiteSpace 风格模板）")
    circular = save(fig, "circular_view.png")

    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    draw_citation_context(ax, CITATION_CONTEXTS, "Chen 2006", "引文上下文（CiteSpace 风格模板）")
    citation_context = save(fig, "citation_context.png")

    fig, ax = plt.subplots(figsize=(11, 7.5))
    draw_structural_variation(ax, g, pos, CLUSTER_NAMES, YMIN, YMAX,
                              "结构性变异分析（CiteSpace 风格模板）",
                              boundary_nodes=["知识图谱", "大模型", "数字治理"],
                              critical_path=["数字治理", "人工智能", "知识图谱", "大模型"])
    structural = save(fig, "structural_variation.png")

    page = write_html([
        cluster_map, cluster_map_cluster, timeline, timezone, burst,
        annual, author, institution, reference, cited_author, journal,
        country, coupling, dual_map, cluster_dependency, landscape, circular,
        citation_context, structural,
    ])
    for p in [cluster_map, cluster_map_cluster, timeline, timezone, burst,
              annual, author, institution, reference, cited_author, journal,
              country, coupling, dual_map, cluster_dependency, landscape, circular,
              citation_context, structural, page]:
        print(p)


if __name__ == "__main__":
    main()
