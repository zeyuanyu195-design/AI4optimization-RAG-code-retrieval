# AI4optimization: LP/MILP Five-Element RAG Code Reference Library (v3 · 305 Cases)

<p align="left">
  <a href="https://raw.githack.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval/main/index.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%8A_%E5%9C%A8%E7%BA%BF%E4%BA%A4%E4%BA%92%E6%B1%87%E6%8A%A5%E9%A1%B5-v3_%E6%9E%84%E5%BB%BA%E6%B5%81%E7%A8%8B%E4%B8%8E%E8%AF%84%E6%B5%8B%E6%80%BB%E8%A7%88_(%E7%82%B9%E5%87%BB%E7%9B%B4%E8%BE%BE)-2563eb?style=for-the-badge" alt="在线交互汇报页" />
  </a>
  <a href="https://raw.githack.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval/main/catalog.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%9A_305%E4%BE%8B%E5%85%A8%E9%87%8F%E7%9B%AE%E5%BD%95-%E5%9C%A8%E7%BA%BF%E6%A3%80%E7%B4%A2%E6%A8%A1%E5%9E%8B%E4%B8%8E%E6%B2%99%E7%9B%92%E4%BB%A3%E7%A0%81-059669?style=for-the-badge" alt="305例全量在线目录" />
  </a>
</p>

> **🌐 在线交互入口（无需下载，浏览器点击即开）**
> - **交互式构建方法与评测汇报页（推荐先看）**：[**在线打开 `index.html`**](https://raw.githack.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval/main/index.html) ｜ [GitHub Pages 镜像](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/) ｜ [HTMLPreview 备用](https://htmlpreview.github.io/?https://github.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval/blob/main/index.html)
> - **305 例全量五要素 · 代数模型 · 沙盒代码交互检索目录**：[**在线打开 `catalog.html`**](https://raw.githack.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval/main/catalog.html) ｜ [GitHub Pages 目录镜像](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html)

---

## 📌 项目简介（v3 全新重构版）

本项目构建了面向大规模 **LP/MILP 数学优化自动建模** 的结构化检索增强生成（RAG）参考库与双通道重排管线：

- **核心检索范式**：保持 **“五要素结构化表示（Sets / Parameters / Variables / Objective / Constraints）+ 分字段 BM25 & BGE-M3 双通道 RRF 检索 + LLM 决策耦合结构重排”** 框架。
- **底层语料库彻底升级（`v2 600例 → v3 305例`）**：剔除旧库中占比 74.3% 的“实例级标量系数倾倒”与硬编码小样本，从 **11 个主流求解器/建模官方示例库（GAMS、GAMSPy、Gurobi、IBM DOcplex、PySCIPOpt、Pyomo、JuMP、Google OR-Tools、PuLP、`python-mip`）+ `FrontierOR` 运筹学顶刊库 + `MIPLIB-NL` 训练语料分片** 重建 **305 例权威案例**：
  1. **100% 索引化代数模型**：严格以集合索引（$\sum, \forall$）表达数学耦合，零标量倾倒；
  2. **100% 外置 CSV 数据 + 目标沙盒纯函数 `def build_model():`**：全部通过评测沙盒 `code_worker.py` AST 白名单检查；
  3. **100% 双求解器精确等价核验**：每个案例均同时经原始建模框架与 `SciPy/HiGHS` 独立求得最优解，满足 $|z_{\text{DSL}} - z_{\text{orig}}| \le \max(10^{-4}, 10^{-5}|z_{\text{orig}}|)$（其中 268/305 例误差 $< 10^{-9}$）；
  4. **真实工业规模分布**：MILP 209 例、LP 96 例，变量数中位数 **117**（旧库仅 10），最高 **15,132** 变量。

---

## 📊 MIPLIB-NL (194 题) 严格配对评测结果

在标准无干扰控制条件下（`deepseek-flash` / V4.1 Flash，`thinking: enabled`, `reasoning_effort = "high"`，本地 `SciPy/HiGHS` **8 并发单线程 / 单题 3600s 上限**，严格要求 `Optimal + 可行性残差达标 + 目标值一致`）：

| 评测子集 / 对照项 | `no_rag` | `v3_rag`（本库 305 例） | 配对净增益 ($\Delta$) | 翻转 (`flip+` / `flip-`) | 双侧精确符号检验 $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **MIPLIB-NL 全集（194 题）** | 69 / 194 (35.57%) | **82 / 194 (42.27%)** | **`+13` (+6.70 pp)** | **18 / 5 (3.60 : 1)** | **$0.0106$（显著）** |
| **去 MIPLIB 同源参考子集（135 题）** | 46 / 135 (34.07%) | **54 / 135 (40.00%)** | **`+8` (+5.93 pp)** | **9 / 1 (9.00 : 1)** | **$0.0215$（显著）** |
| — Easy 1/3（最快 65 题） | 37 | **40** | `+3` | 6 / 3 | — |
| — Medium 1/3（中间 65 题） | 27 | **33** | **`+6`** | 8 / 2 | — |
| — Hard 1/3（最难 64 题） | 5 | **9** | **`+4`（相对 +80%）** | **4 / 0** | — |
| *对比：旧 600 库 `v2.1` 历史基线* | *78 / 194* | *82 / 194* | *`+4` (+2.06 pp)* | *15 / 11 (1.36 : 1)* | *$0.557$（不显著）* |

- **负翻转大幅削减且旧痛点清零**：翻负题由旧库的 11 题降至 **5 题（-54.5%）**；旧库 `loss_trace` 记录的 11 道翻负题在 `v3` 新库下**负翻转 100% 归零**（其中 `30n20b8` 逆转为 `flip+`，`mas74`、`h80x6320d` 等 7 题恢复正确）。
- **真正赋能中高难工业建模**：净增益中 **76.9%（`+10 / +13`）来自中等与最难 2/3 题段**（如固定费用网络设计 `h50x2450` 命中 `gurobi_examples-offshore_wind_farming`，从 `3600s` 超时直接加速至 **`3.2s` 求得最优**）。

---

## 📁 仓库目录结构

```text
├── index.html                        # 🌐 在线交互主汇报页（构建方法、新旧真题解剖、305题筛选与评测结果）
├── catalog.html                      # 📚 305 例全量案例在线阅读器（展开查看五要素/代数模型/沙盒代码）
├── data/
│   ├── corpus_v3.jsonl               # v3 语料库主体（305 例完整三段文本、五要素、双求解器核验证书与防泄漏记录）
│   ├── documents_v3.json             # 检索端五要素结构化文档与归一化字段
│   ├── index_five_elements/          # 预计算的 BGE-M3 五字段稠密向量矩阵 5 × (305, 1024) 与 SHA-256 清单
│   ├── cases/<case_id>/              # 全部 305 例独立案例包（含外置 data/*.csv、manifest.json、build_model.py）
│   ├── v3_summary.json               # 305 例核验指标汇总表
│   ├── v3_retrieval_diagnostics.json # MIPLIB-NL 194 题检索覆盖与 RRF 诊断
│   └── miplib_v3_high_report.json    # MIPLIB-NL 双臂配对评测原始汇总报告
└── retriever/                        # 五要素双通道检索、沙盒评估与缓存管线（Python）
    ├── elements.py                   # 五要素归一化与字段权重 (.35 / .25 / .20 / .10 / .10)
    ├── retrieval.py                  # BM25 + BGE-M3 双通道 RRF 融合、分组去重与 12288-token 预算装填
    ├── code_eval.py / code_worker.py # 受控 AST 白名单沙盒构建器与 SciPy/HiGHS 残差判分器
    └── runtime.py                    # 求解与通用 I/O 运行时
```

---

## 🗂️ 13 个权威语料来源构成（共 305 例）

| 来源子库 | 准入题数 | 原始生态与代表领域 |
| :--- | :---: | :--- |
| `gamslib` | 87 | GAMS 官方模型库（化工配料、生产库存、多商品流、集合划分） |
| `FrontierOR` | 48 | 运筹学期刊论文模型（库存路径 IRP、双层线性化、网络设计、多期排班） |
| `gurobi_examples` | 43 | Gurobi 官方建模案例集（海上风电网规划、铁路调度、设施选址、劳动力排班） |
| `gamspy_examples` | 38 | GAMSPy 官方代数模型（输电网扩展 TEP、PMU 相量覆盖、带容量批量计划 CLSP） |
| `pyscipopt_examples` | 16 | SCIP / PySCIPOpt 官方案例（资源受限项目调度 RCPSP、多维背包、选址） |
| `docplex_examples` | 13 | IBM CPLEX DOcplex 工业案例（7,680 变量机组组合 UCP、护士排班、装箱问题） |
| `MIPLIB-NL` | 13 | `overlap_v4` 互斥训练语料分片（集装箱拖运、图染色、不可行性边界结构） |
| `jump_tutorials` | 11 | Julia JuMP 官方建模教程（网络流、投资组合、切割下料） |
| `pulp_examples` / `python_mip` | 15 | COIN-OR 经典建模案例（8 + 7：切割模式选择、TSP 子回路消除、二级选址） |
| `pyomo_gallery` / `pyomo_examples` | 14 | Pyomo 官方与画廊案例（8 + 6：条带装箱、反应堆调度、作业车间） |
| `ortools_examples` | 7 | Google OR-Tools MIP 案例（分组指派、装箱问题） |

---

## 🚀 快速加载与检索示例

```python
import json, sys
sys.path.insert(0, "retriever")

# 1. 直接读取 305 例语料或五要素文档
docs = json.load(open("data/documents_v3.json", encoding="utf-8"))
print(f"Loaded {len(docs)} v3 cases")  # 305

# 2. 结合本地 BGE-M3 编码器直接加载预计算索引 data/index_five_elements 进行双通道检索
from retrieval import Retriever
# retriever = Retriever(encoder=your_bge_m3_model)
# result = retriever.search(query_five_elements)
```

## 📄 许可说明

各案例均保留原始公开来源元数据（`source_dataset`、`source_url`、`license`），仅用于学术研究与基准评测。
