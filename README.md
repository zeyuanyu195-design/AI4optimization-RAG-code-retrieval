# AI4optimization: LP/MILP Five-Element RAG Code Reference Library (305 Cases)

<p align="left">
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%8A_%E5%9C%A8%E7%BA%BF%E4%BA%A4%E4%BA%92%E6%B1%87%E6%8A%A5%E9%A1%B5-%E6%9E%84%E5%BB%BA%E6%B5%81%E7%A8%8B%E4%B8%8E%E8%AF%84%E6%B5%8B%E6%80%BB%E8%A7%88_(%E7%82%B9%E5%87%BB%E7%9B%B4%E8%BE%BE)-2563eb?style=for-the-badge" alt="在线交互汇报页" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%A7%AA_%E6%B6%88%E8%9E%8D%E4%B8%8E%E7%A5%9E%E7%BB%8F%E7%AC%A6%E5%8F%B7%E8%BF%AD%E4%BB%A3-%E5%90%84%E6%96%B9%E6%B3%95%E6%B5%81%E7%A8%8B%E4%B8%8E%E7%BB%93%E6%9E%9C_(82%E2%86%9292)-7c3aed?style=for-the-badge" alt="消融与迭代流程页" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%9A_305%E4%BE%8B%E5%85%A8%E9%87%8F%E7%9B%AE%E5%BD%95-%E5%9C%A8%E7%BA%BF%E6%A3%80%E7%B4%A2%E6%A8%A1%E5%9E%8B%E4%B8%8E%E6%B2%99%E7%9B%92%E4%BB%A3%E7%A0%81-059669?style=for-the-badge" alt="305例全量在线目录" />
  </a>
</p>

> **🌐 官方 GitHub Pages 在线交互入口（无需下载，浏览器点击即开）**
> - **交互式消融实验与神经符号迭代全流程页（新增 · 含 7 组方法流程图解与 194 题逐题对比）**：[**https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html**](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html)
> - **交互式构建流程与基础评测汇报页**：[**https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/**](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/)
> - **305 例全量五要素 · 代数模型 · 沙盒代码交互检索目录**：[**https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html**](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html)

---

## 📌 项目简介

本项目提供面向大规模 **LP/MILP 数学优化自动建模** 的 **305 例五要素结构化参考案例库** 与 **双通道检索重排管线**：

- **检索与重排框架**：“五要素结构化表示（Sets / Parameters / Variables / Objective / Constraints）+ 分字段 BM25 & BGE-M3 双通道 RRF 检索 + LLM 决策耦合结构重排（选择性池过滤 + 12,288-token 上下文装填）”。
- **305 例权威案例库核心规范**：采自 **11 个主流求解器/建模官方示例库（GAMS、GAMSPy、Gurobi、IBM DOcplex、PySCIPOpt、Pyomo、JuMP、Google OR-Tools、PuLP、`python-mip`）+ `FrontierOR` 运筹学期刊论文库 + `MIPLIB-NL` 训练语料分片**：
  1. **100% 索引化代数模型**：严格以集合索引（$\sum, \forall$）表达数学耦合；
  2. **100% 外置 CSV 数据 + 目标沙盒纯函数 `def build_model():`**：全部通过评测沙盒 `code_worker.py` AST 白名单检查；
  3. **100% 双求解器精确等价核验**：每个案例均同时经原始建模框架与 `SciPy/HiGHS` 独立求得最优解，满足 $|z_{\text{DSL}} - z_{\text{orig}}| \le \max(10^{-4}, 10^{-5}|z_{\text{orig}}|)$（其中 268/305 例误差 $< 10^{-9}$）；
  4. **工业规模分布**：MILP 209 例、LP 96 例，变量数中位数 **117**，最高 **15,132** 变量。

---

## 📊 MIPLIB-NL (194 题) 严格配对评测结果

**标准实验设置**：
- **实验模型**：`DeepSeek V4.1 Flash`（API 模型 ID：`deepseek-flash`），开启思考模式（`thinking: enabled`），**思考强度 `high`（`reasoning_effort = "high"`）**（重排、双臂代码生成及 1 轮构建报错修复全程统一配置）。
- **求解器与时间上限**：`SciPy / HiGHS`，8 并发（单进程单线程 `threads = 1`），**单题求解时间上限 1 小时（`3600s`）**。
- **严格判分标准**：必须求得 `Optimal` + 通过可行性/整性残差独立校验 + 最优目标值与金标一致（不可行题须严格证伪可行性）。

| 评测分层 | `no_rag` | `RAG`（本库 305 例） | 配对净增益 ($\Delta$) | 翻转 (`flip+` / `flip-`) | 双侧精确符号检验 $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Easy 1/3（最快 65 题）** | 37 | **40** | `+3` | 6 / 3 | — |
| **Medium 1/3（中间 65 题）** | 27 | **33** | **`+6`** | 8 / 2 | — |
| **Hard 1/3（最难 64 题）** | 5 | **9** | **`+4`（相对 +80%）** | **4 / 0** | — |
| **MIPLIB-NL 全集（194 题）** | **69 / 194 (35.57%)** | **82 / 194 (42.27%)** | **`+13` (+6.70 pp)** | **18 / 5 (3.60 : 1)** | **$0.0106$（显著）** |

- **显著赋能中高难工业建模**：净增益中 **76.9%（`+10 / +13`）来自中等与最难 2/3 题段**（如固定费用网络设计 `h50x2450` 命中 `gurobi_examples-offshore_wind_farming`，从 `3600s` 超时直接加速至 **`3.2s` 求得精确最优**），同时建模偏差 `objective_mismatch` 从 32 题降至 24 题。

### 🧪 消融实验与神经符号验证迭代进阶结果（同机同环境全量 194 题）

在统一实验环境下进一步验证**机制级易错标签（`modeling_pitfalls`）**与**沙盒可执行神经符号验证（CEGAR 门控与双候选对比反例仲裁）**（交互式方法流程与逐题结果详见 [**ablation.html**](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html)）：

| 实验组别与方法 | 候选预算 | 正确题数 / 194 | 准确率 | 相对 `no_rag` ($\Delta$ / 双侧 $p$) | 相对原 `v3_rag` ($\Delta$) | `invalid_code` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 0. `no_rag` 无检索基线 | `k=1` | 69 | 35.57% | — | -13 | 20 |
| 1. 原方法（`v3_rag`） | `k=1` | 82 | 42.27% | `+13` ($0.0106$) | — | 22 |
| 2. 原方法 + 单模型反例纠错（`+NS`） | `k=1` | 83 | 42.78% | `+14` ($0.0066$) | `+1` | 22 |
| 3. **原方法 + 机制级易错标签（`+Pitfalls`）** | `k=1` | **87** | **44.85%** | **`+18`** ($0.00091$) | **`+5`** | **4** |
| 4. 易错标签 + 首轮无门控反例纠错 | `k=1` | 85 | 43.81% | `+16` ($0.0052$) | `+3` | 4 |
| 5. **夜间迭代 R2：易错标签 + CEGAR 严格门控 + 构建恢复** | `k=1` | **88** | **45.36%** | **`+19`** ($0.00055$) | **`+6`** | **1** |
| 6. **夜间迭代 R3：无真值双候选神经符号对比仲裁** | `k=2` | **92** | **47.42%** | **`+23`** ($5.65\times 10^{-6}$) | **`+10`** ($0.0063$) | **1** |

---

## 📁 仓库目录结构

```text
├── index.html                        # 🌐 在线交互主汇报页（六步构建流水线、标准真题解剖、305题目录与实测结果）
├── ablation.html                     # 🧪 消融实验与神经符号验证迭代交互页（7种方法流程图解、反例解剖与194题逐题矩阵）
├── catalog.html                      # 📚 305 例全量案例在线阅读器（展开查看五要素/代数模型/沙盒代码）
├── data/
│   ├── corpus_v3.jsonl               # 语料库主体（305 例完整三段文本、五要素、双求解器核验证书与防泄漏记录）
│   ├── pitfalls_v3.json              # 305 例机制级易错建模护栏标签（modeling_pitfalls）
│   ├── documents_v3.json             # 检索端五要素结构化文档与归一化字段
│   ├── index_five_elements/          # 预计算的 BGE-M3 五字段稠密向量矩阵 5 × (305, 1024) 与 SHA-256 清单
│   ├── cases/<case_id>/              # 全部 305 例独立案例包（含外置 data/*.csv、manifest.json、build_model.py）
│   ├── v3_summary.json               # 305 例核验指标汇总表
│   ├── v3_retrieval_diagnostics.json # MIPLIB-NL 194 题检索覆盖与 RRF 诊断
│   ├── miplib_v3_high_report.json    # MIPLIB-NL 双臂配对评测原始汇总报告
│   ├── round1_2x2_ablation_summary.json # 首轮 2x2 消融实验汇总报告
│   ├── round2_cegar_report.json      # R2 严格 CEGAR 反例门控与紧凑构建恢复报告（88/194）
│   └── round3_comparative_report.json # R3 无真值双候选神经符号对比仲裁报告（92/194）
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

# 1. 直接读取 305 例五要素文档
docs = json.load(open("data/documents_v3.json", encoding="utf-8"))
print(f"Loaded {len(docs)} cases")  # 305

# 2. 结合本地 BGE-M3 编码器直接加载预计算索引 data/index_five_elements 进行双通道检索
from retrieval import Retriever
# retriever = Retriever(encoder=your_bge_m3_model)
# result = retriever.search(query_five_elements)
```

## 📄 许可说明

各案例均保留原始公开来源元数据（`source_dataset`、`source_url`、`license`），仅用于学术研究与基准评测。
