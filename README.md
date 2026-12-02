# AI4optimization: LP/MILP RAG Code Retrieval

面向 LP/MILP 建模的检索增强生成（RAG）案例库：**600 例"五要素"结构化建模案例 + 双通道检索管线 + 结构感知重排（v2）**。

在 194 道 MIPLIB-NL 派生测试题上，配合参考案例生成的建模代码求解正确率达到 **85/194**，对比：

| 用例方式 | 正确率 |
|---|---|
| 不用 RAG（no_RAG） | 73/194 |
| 原 Top3（检索排序直接取前 3） | 80/194 |
| 门控 Top3（逐个收/弃判断） | 83/194 |
| **v2（结构感知重排，本库配套方法）** | **85/194** |

> 严格评分 = HiGHS 求最优 + 可行性残差校验 + 目标值一致；v2 vs no_RAG 配对符号检验 p≈0.050。
> 单次运行噪声地板约 ±4–8 题（同配置重复采样实测），阶梯方向一致但逐级差在噪声范围内。
>
> **实验模型**：DeepSeek `deepseek-flash`（API 模型 ID，对应 DeepSeek V4.1 Flash；官方目录仅此与 `deepseek-v4-pro` 两个 ID）。
> 重排与生成两阶段共用同一模型：思考模式开启（`thinking: enabled`）、`reasoning_effort = low`、temperature 默认、max_tokens 393216。
> 全部 359 个服务端响应的 model 字段一致，且均含推理内容。检索编码用本地 BGE-M3。

## 📖 交互式报告

**[`rag_method_report.html`](rag_method_report.html)** — 单文件交互页面（无外部依赖，下载后双击即开），包含：库构建方法、五要素提取设计、检索管线图解、v2 与原 Top3 的逐题对比明细（194 题可筛选/搜索）。

## 📁 仓库结构

```
├── rag_method_report.html   # 交互式方法与结果报告
├── catalog.html             # 案例库浏览目录（600 例可检索目录）
├── data/
│   ├── corpus_600.jsonl     # 案例库主体：600 例（题面/数学模型/代码/五要素/审校元数据）
│   └── documents_600.json   # 检索索引用的五要素文档（含归一化表示）
└── retriever/               # 检索管线代码（Python）
    ├── elements.py          # 五要素 schema（v4.1）、归一化、字段权重
    ├── five_elements.py     # 五要素抽取提示词与结构校验
    ├── retrieval.py         # BM25 + BGE-M3 双通道、RRF 融合、分组去重、上下文打包
    ├── embeddings.py        # BGE-M3 字段编码（2048-token 分块加权池化）
    └── ...                  # 评测与辅助模块
```

## 🔍 五要素表示

每个案例与新问题都抽取为同一结构（schema `five-fields-grounded-business-v4.1`），使匹配发生在"结构化数学描述"空间而非自然语言叙事空间：

| 字段 | 内容 |
|---|---|
| **Sets** | 实体/索引集及含义 |
| **Parameters** | 已知常数与索引参数族（含义、单位、取值） |
| **Variables** | 决策量：符号/索引、业务含义、论证过的域 |
| **Objective** | min/max 目标表达式 + 业务含义 |
| **Constraints** | 逐族索引表达式（一条代表一族），保留边界/整性/耦合条件 |

## ⚙️ 检索管线

```
五要素归一化（数值掩码、激活字段判定）
  → 每字段 BM25（k₁=2.5, b=0.75） + BGE-M3 稠密余弦（2048-token 分块加权池化）
  → 每通道 top-60 → RRF 融合: w_f × [0.5/(60+rank_bm25) + 0.5/(60+rank_dense)]
  → 字段加权: constraints .35 / variables .25 / objective .20 / sets .10 / parameters .10
  → 分组去重（同 group_id 只留最优）→ 候选池 20
  → v2 结构重排: LLM 按决策结构耦合联合比较，选 0–3 例（可弃权），12288-token 预算装填
```

检索质量（40 个有同族金标参考的题，留族验证）：**recall@1 = 52.5%，recall@20 = 87.5%** —— 金标几乎总能进池，第一名判别力有限，因此把最终选例交给重排层。

## 🗂️ 案例库构成

600 例来自 13 个自然语言优化建模数据集：TREX 106、OptMath 101、OR-Instruct 96、EvoStep 78、FrontierOR 58、Text2Opt 53、NL4opt 47、MIPLIB-NL 27、Gurobi 10、IndustryOR 10、Pyomo/MIP 6、Docplex 3、ReSocratic 5（共 597 个去重组）。约 180 例带求解器验证证据，全部案例含题面、数学模型、可运行建模代码与审校元数据。

**数据隔离**：MIPLIB-NL 223 题切分为 194 测试题 + 27 库内参考案例，二者互斥；重排门控只见五要素文本，不含代码、金标或结果。

## 🚀 快速使用

```python
import json
docs = json.load(open("data/documents_600.json", encoding="utf-8"))
print(len(docs), "cases")            # 600
print(docs[0]["normalized_elements"]["constraints"][:200])
```

用自己的五要素查询调用 `retriever/retrieval.py` 的 `Retriever.search()` 即可获得排序候选（需本地 BGE-M3 权重用于稠密通道；BM25 通道无需任何模型）。

## 📄 许可与来源

案例来自公开学术数据集（TREX、OptMath、NL4opt、MIPLIB-NL 等），各条目的 `source_dataset` / `source_url` / `license` 字段记录原始来源。本仓库仅用于研究目的。
