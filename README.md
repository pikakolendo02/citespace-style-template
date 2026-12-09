# CiteSpace Style Template

[中文](#中文) | [English](#english)

一个 headless、agent-friendly 的 Python 文献计量可视化模板。它复刻 CiteSpace 成品图的视觉编码，但不使用 CiteSpace 源码，也不是 CiteSpace 的官方替代品。

A headless, agent-friendly Python template for CiteSpace-style bibliometric visualizations. It reproduces the visual language of published CiteSpace maps without using CiteSpace source code and is not an official replacement.

---

## 画廊 / Gallery

完整画廊：[`index.html`](index.html)

| 聚类视图 | 聚类配色 |
|---|---|
| ![聚类视图](figures/cluster_map.png) | ![聚类配色](figures/cluster_map_cluster_color.png) |
| ![关键词时间线](figures/timeline.png) | ![关键词时区图](figures/timezone.png) |
| ![突现关键词](figures/burst.png) | ![作者共现](figures/author_cooccurrence.png) |
| ![文献共被引](figures/reference_cocitation.png) | ![双图叠加](figures/dual_map_overlay.png) |
| ![景观视图](figures/landscape.png) | ![环形视图](figures/circular_view.png) |
| ![OpenAlex 真实数据](figures/openalex_balanced.png) | ![OpenAlex 时间线](figures/openalex_timeline.png) |

<details>
<summary>展开全部 29 张 / Expand all 29 images</summary>

| 图 1 | 图 2 |
|---|---|
| ![关键词聚类](figures/cluster_map.png) | ![关键词聚类配色](figures/cluster_map_cluster_color.png) |
| ![关键词时间线](figures/timeline.png) | ![关键词时区图](figures/timezone.png) |
| ![突现关键词](figures/burst.png) | ![年发文量](figures/annual_production.png) |
| ![作者共现](figures/author_cooccurrence.png) | ![机构共现](figures/institution_cooccurrence.png) |
| ![文献共被引](figures/reference_cocitation.png) | ![作者共被引](figures/author_cocitation.png) |
| ![期刊共被引](figures/journal_cocitation.png) | ![国家合作网络](figures/country_collaboration.png) |
| ![文献耦合](figures/bibliographic_coupling.png) | ![双图叠加](figures/dual_map_overlay.png) |
| ![聚类依赖](figures/cluster_dependency.png) | ![景观视图](figures/landscape.png) |
| ![环形视图](figures/circular_view.png) | ![引文上下文](figures/citation_context.png) |
| ![结构性变异分析](figures/structural_variation.png) | ![OpenAlex 默认配色](figures/openalex_balanced.png) |
| ![OpenAlex 密集版](figures/openalex_dense.png) | ![OpenAlex 展示版](figures/openalex_presentation.png) |
| ![OpenAlex science mapping](figures/openalex_science_mapping.png) | ![OpenAlex bibliometrics](figures/openalex_bibliometrics.png) |
| ![OpenAlex research evaluation](figures/openalex_research_evaluation.png) | ![OpenAlex knowledge graph](figures/openalex_knowledge_graph.png) |
| ![OpenAlex 年发文量](figures/openalex_annual_production.png) | ![OpenAlex 时间线](figures/openalex_timeline.png) |
| ![OpenAlex 时区图](figures/openalex_timezone.png) |  |

</details>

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
# 或从 GitHub 安装 / Or install from GitHub
pip install git+https://github.com/pikakolendo02/citespace-style-template.git
```

依赖：Python 3.9+、NumPy、Matplotlib、NetworkX。

### 快速开始

```bash
python render_demo.py
python openalex_demo.py --query "bibliometric mapping" --per-page 150
python openalex_gallery.py
```

`render_demo.py` 使用 dummy data 生成全部图型；`openalex_demo.py` 会从 OpenAlex 拉取一批真实文献，生成 70 个关键词的共现网络，并输出默认、密集、展示三种缩放版本；`openalex_gallery.py` 会额外生成 science mapping、bibliometrics、research evaluation、knowledge graph 四个专题，以及真实数据的年发文量、时间线和时区图。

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

### Agent 接入

项目提供三种接入方式：Python 函数、JSON CLI、MCP 工具封装。

**1. Python tool calling**

直接把 `render_keyword_map()` 暴露给支持 function calling 的 agent：

```python
from agent_adapter import render_keyword_map

result = render_keyword_map({
    "title": "Keyword co-occurrence",
    "year_range": [2010, 2025],
    "color_mode": "cluster",
    "cluster_names": {"0": "digital governance", "1": "artificial intelligence"},
    "nodes": [
        {"id": "digital governance", "cluster": 0, "freq": 30, "year": 2018},
        {"id": "artificial intelligence", "cluster": 1, "freq": 40, "year": 2020},
    ],
    "edges": [
        {"source": "digital governance", "target": "artificial intelligence", "weight": 5},
    ],
    "style": {"font_scale": 1.1, "node_scale": 1.2, "edge_scale": 0.9},
    "output": "map.png",
})
```

返回值是 JSON 可序列化清单，包含 `ok`、输出路径、节点数、边数、聚类数和样式配置。

**2. JSON stdin/stdout CLI**

```bash
cat job.json | citespace-agent
citespace-agent --input job.json --mode keyword
citespace-agent --input openalex_job.json --mode openalex
```

`job.json` 的最小结构：

```json
{
  "title": "Keyword co-occurrence",
  "year_range": [2010, 2025],
  "color_mode": "cluster",
  "cluster_names": {"0": "digital governance", "1": "artificial intelligence"},
  "nodes": [
    {"id": "digital governance", "cluster": 0, "freq": 30, "year": 2018},
    {"id": "artificial intelligence", "cluster": 1, "freq": 40, "year": 2020}
  ],
  "edges": [
    {"source": "digital governance", "target": "artificial intelligence", "weight": 5}
  ],
  "style": {"font_scale": 1.1, "node_scale": 1.2, "edge_scale": 0.9},
  "output": "map.png"
}
```

**3. MCP 封装建议**

在 MCP server 中注册一个 `render_keyword_map` 工具，参数使用上面的 JSON schema，工具内部调用 `agent_adapter.render_keyword_map()`，再把返回的 manifest 作为工具结果返回即可。OpenAlex 模式对应 `render_openalex_map()`，额外接收 `query`、`per_page`、`max_keywords`。

### 在你的 Agent 里快速安装

把下面这段直接复制给你的 coding agent 或通用 agent：

```text
请帮我在当前环境安装 citespace-style-template，并完成一次最小验证：

1. 运行 pip install git+https://github.com/pikakolendo02/citespace-style-template.git
2. 运行 python -c "import citespace_style, agent_adapter" 验证安装
3. 阅读 README 中的 Agent integration 部分
4. 运行 citespace-style-demo 生成一份 dummy data 画廊；如果运行太慢，可改用 agent_adapter.render_keyword_map() 只画一张最小网络图
5. 把生成的图片路径和 JSON manifest 返回给我

如果我随后提供 nodes/edges JSON，请使用 citespace-agent --input job.json --mode keyword 渲染；如果是文献检索任务，可使用 citespace-agent --input openalex_job.json --mode openalex。

不要修改 GitHub 仓库。遇到网络、权限或依赖冲突时，先说明具体阻塞，不要静默跳过。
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
# 或从 GitHub 安装 / Or install from GitHub
pip install git+https://github.com/pikakolendo02/citespace-style-template.git
```

Requires Python 3.9+, NumPy, Matplotlib, and NetworkX.

### Quick start

```bash
python render_demo.py
python openalex_demo.py --query "bibliometric mapping" --per-page 150
python openalex_gallery.py
```

The first command renders every supported view with dummy data. The second fetches a small OpenAlex sample and renders a 70-keyword co-occurrence network in balanced, dense, and presentation styles. The third builds four additional OpenAlex topic maps plus real-data annual production, timeline, and timezone views.

### Typography and marker scaling

```python
from citespace_style import configure_style

configure_style(font_scale=1.15, node_scale=1.25, edge_scale=0.90)
```

The multipliers apply to titles, cluster labels, node labels, ticks, node sizes, burst markers, centrality rings, stars, links, and arrows. Dense networks automatically use lighter hulls and links, smaller nodes, peripheral cluster labels, and tree rings on only the top eight nodes.

### Agent integration

Three integration paths are supported: Python functions, a JSON CLI, and MCP tool wrappers.

**1. Python tool calling**

Expose `render_keyword_map()` directly to a function-calling agent:

```python
from agent_adapter import render_keyword_map

result = render_keyword_map({
    "title": "Keyword co-occurrence",
    "year_range": [2010, 2025],
    "color_mode": "cluster",
    "cluster_names": {"0": "digital governance", "1": "artificial intelligence"},
    "nodes": [
        {"id": "digital governance", "cluster": 0, "freq": 30, "year": 2018},
        {"id": "artificial intelligence", "cluster": 1, "freq": 40, "year": 2020},
    ],
    "edges": [
        {"source": "digital governance", "target": "artificial intelligence", "weight": 5},
    ],
    "style": {"font_scale": 1.1, "node_scale": 1.2, "edge_scale": 0.9},
    "output": "map.png",
})
```

The return value is a JSON-serializable manifest with `ok`, output path, node/edge/cluster counts, and style settings.

**2. JSON stdin/stdout CLI**

```bash
cat job.json | citespace-agent
citespace-agent --input job.json --mode keyword
citespace-agent --input openalex_job.json --mode openalex
```

Minimal `job.json`:

```json
{
  "title": "Keyword co-occurrence",
  "year_range": [2010, 2025],
  "color_mode": "cluster",
  "cluster_names": {"0": "digital governance", "1": "artificial intelligence"},
  "nodes": [
    {"id": "digital governance", "cluster": 0, "freq": 30, "year": 2018},
    {"id": "artificial intelligence", "cluster": 1, "freq": 40, "year": 2020}
  ],
  "edges": [
    {"source": "digital governance", "target": "artificial intelligence", "weight": 5}
  ],
  "style": {"font_scale": 1.1, "node_scale": 1.2, "edge_scale": 0.9},
  "output": "map.png"
}
```

**3. MCP wrapper pattern**

Register a `render_keyword_map` MCP tool using the JSON schema above, call `agent_adapter.render_keyword_map()` inside the tool, and return the manifest as the tool result. OpenAlex mode maps to `render_openalex_map()` and additionally accepts `query`, `per_page`, and `max_keywords`.

### Quick install prompt for your agent

Copy the following prompt into your coding agent or general-purpose agent:

```text
Please install citespace-style-template in the current environment and run a minimal verification:

1. Run pip install git+https://github.com/pikakolendo02/citespace-style-template.git
2. Run python -c "import citespace_style, agent_adapter" to verify the installation
3. Read the Agent integration section in the README
4. Run citespace-style-demo to generate the dummy-data gallery. If it is too slow, use agent_adapter.render_keyword_map() to render only one minimal network map
5. Return the generated image paths and JSON manifest to me

If I provide nodes/edges JSON later, render it with citespace-agent --input job.json --mode keyword. For literature-search tasks, you may use citespace-agent --input openalex_job.json --mode openalex.

Do not modify the GitHub repository. If you hit network, permission, or dependency conflicts, explain the exact blocker instead of silently skipping steps.
```

### Data and scope

The OpenAlex demo uses public metadata and needs no API key. Raw API responses are not bundled. The project reproduces visual conventions, not the complete CiteSpace algorithm suite. Clustering, layout, and network metrics are supplied by NetworkX or the caller. Burst, dual-map, citation-context, and structural-variation views are visual templates and do not claim numerical equivalence with CiteSpace.

### License

MIT. See [`LICENSE`](LICENSE).
