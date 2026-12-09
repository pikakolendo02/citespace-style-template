# CiteSpace Style Template

[中文](#中文) | [English](#english)

一个 headless、agent-friendly 的 Python 文献计量可视化模板。它复刻 CiteSpace 成品图的视觉编码，但不使用 CiteSpace 源码，也不是 CiteSpace 的官方替代品。

A headless, agent-friendly Python template for CiteSpace-style bibliometric visualizations. It reproduces the visual language of published CiteSpace maps without using CiteSpace source code and is not an official replacement.

---

## 中文

### 能画什么

- 年发文量
- 关键词共现与聚类
- 关键词时间线、时区图
- 突现关键词
- 作者共现、机构共现、国家合作网络
- 文献共被引、作者共被引、期刊共被引
- 文献耦合
- 双图叠加
- 聚类依赖图
- 三维景观视图
- 环形视图
- 引文上下文
- 结构性变异分析

画廊：[`index.html`](index.html)

![聚类视图](figures/cluster_map.png)

![OpenAlex 真实数据压测](figures/openalex_balanced.png)

### 安装

```bash
pip install -e .
```

依赖：Python 3.9+、NumPy、Matplotlib、NetworkX。

### 快速开始

```bash
python render_demo.py
python openalex_demo.py --query "bibliometric mapping" --per-page 150
```

`render_demo.py` 使用 dummy data 生成全部图型；`openalex_demo.py` 会从 OpenAlex 拉取一批真实文献，生成 70 个关键词的共现网络，并输出默认、密集、展示三种缩放版本。

### 字号与散点大小

所有主要绘图函数共用一套全局缩放接口：

```python
from citespace_style import configure_style

configure_style(
    font_scale=1.15,   # 标题、聚类标签、节点标签、刻度字号
    node_scale=1.25,   # 节点、突现点、中心性环、星号大小
    edge_scale=0.90,   # 连线与箭头粗细
)
```

高密度网络会自动降低聚类区域透明度、连线透明度和节点尺寸，并把聚类标签移到聚类外缘，避免中心区域糊成一团。树轮环只绘制频次最高的 8 个节点。

### 最小 API 示例

```python
import matplotlib.pyplot as plt
import networkx as nx
from citespace_style import draw_cluster_map, setup_style

setup_style()
g = nx.Graph()
g.add_node("digital governance", cluster=0, freq=30, year=2018)
g.add_node("artificial intelligence", cluster=1, freq=40, year=2020)
g.add_edge("digital governance", "artificial intelligence", weight=5)
pos = nx.spring_layout(g, seed=7)

fig, ax = plt.subplots(figsize=(8, 5))
draw_cluster_map(
    ax, g, pos,
    {0: "digital governance", 1: "artificial intelligence"},
    2010, 2025,
    "Keyword co-occurrence",
    color_mode="cluster",
)
fig.savefig("map.png", dpi=180, bbox_inches="tight")
```

### 真实数据说明

OpenAlex 示例只使用公开元数据，不需要 API key。脚本默认查询 `bibliometric mapping`，可通过 `--query` 修改。OpenAlex 的数据以 CC0 提供；本仓库不内置原始抓取结果。

### 设计边界

- 复刻的是视觉风格，不是 CiteSpace 的完整算法实现。
- 聚类、布局和网络指标由 NetworkX 或调用方提供。
- 突现词、双图叠加、引文上下文和结构性变异分析目前提供示意模板，不宣称与 CiteSpace 的专有实现数值完全一致。
- 输入数据质量决定结果质量；正式研究应核对原始导出记录。

### 许可证

MIT，见 [`LICENSE`](LICENSE)。

---

## English

### Supported views

- Annual scientific production
- Keyword co-occurrence and clustering
- Keyword timeline and timezone views
- Keyword burstness
- Author, institution, and country collaboration networks
- Reference, author, and journal co-citation networks
- Bibliographic coupling
- Dual-map overlays
- Cluster dependency maps
- 3D density landscapes
- Circular cluster views
- Citation-context networks
- Structural variation analysis

Gallery: [`index.html`](index.html)

### Installation

```bash
pip install -e .
```

Requires Python 3.9+, NumPy, Matplotlib, and NetworkX.

### Quick start

```bash
python render_demo.py
python openalex_demo.py --query "bibliometric mapping" --per-page 150
```

The first command renders every supported view with dummy data. The second fetches a small OpenAlex sample and renders a 70-keyword co-occurrence network in balanced, dense, and presentation styles.

### Typography and marker scaling

```python
from citespace_style import configure_style

configure_style(font_scale=1.15, node_scale=1.25, edge_scale=0.90)
```

The multipliers apply to titles, cluster labels, node labels, ticks, node sizes, burst markers, centrality rings, stars, links, and arrows. Dense networks automatically use lighter hulls and links, smaller nodes, peripheral cluster labels, and tree rings on only the top eight nodes.

### Data and scope

The OpenAlex demo uses public metadata and needs no API key. Raw API responses are not bundled. The project reproduces visual conventions, not the complete CiteSpace algorithm suite. Clustering, layout, and network metrics are supplied by NetworkX or the caller. Burst, dual-map, citation-context, and structural-variation views are visual templates and do not claim numerical equivalence with CiteSpace.

### License

MIT. See [`LICENSE`](LICENSE).
