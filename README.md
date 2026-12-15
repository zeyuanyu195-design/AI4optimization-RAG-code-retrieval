# AI4optimization: 305-Case Five-Element LP/MILP RAG Reference Library & R3-Fusion Neuro-Symbolic Modeling Pipeline

<p align="left">
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/v3_fusion_pure194_slides.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%8E%AF_R3--Fusion_%E6%B1%87%E6%8A%A5_Slides-%E6%9C%BA%E5%88%B6%E6%B5%81%E7%A8%8B%E4%B8%8E%E5%8F%8C%E5%9F%BA%E5%87%86%E7%BB%93%E6%9E%9C_(%E5%9C%A8%E7%BA%BF%E9%A2%84%E8%A7%88)-0f766e?style=for-the-badge" alt="R3-Fusion Slides" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/multi_benchmarks_7sets_slides.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%88_7_%E5%A4%A7%E5%9F%BA%E5%87%86_776_%E9%A2%98%E6%80%BB%E8%A7%88-Low_%E4%B8%8E_Disabled_%E5%AF%B9%E6%AF%94_Slides-1d4ed8?style=for-the-badge" alt="7 Benchmarks Slides" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%8A_%E8%AF%AD%E6%96%99%E5%BA%93%E6%9E%84%E5%BB%BA%E4%B8%BB%E9%A1%B5-%E5%85%AD%E6%AD%A5%E6%B5%81%E6%B0%B4%E7%BA%BF%E4%B8%8E%E6%A0%B8%E9%AA%8C-2563eb?style=for-the-badge" alt="在线交互汇报页" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%A7%AA_%E6%97%A9%E6%9C%9F%E6%B6%88%E8%9E%8D%E4%BA%A4%E4%BA%92%E9%A1%B5-High_%E6%A1%A3%E8%BF%AD%E4%BB%A3_(82%E2%86%9292)-7c3aed?style=for-the-badge" alt="消融与迭代流程页" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%9A_305%E4%BE%8B%E5%85%A8%E9%87%8F%E7%9B%AE%E5%BD%95-%E5%9C%A8%E7%BA%BF%E6%A3%80%E7%B4%A2%E6%A8%A1%E5%9E%8B%E4%B8%8E%E6%B2%99%E7%9B%92%E4%BB%A3%E7%A0%81-059669?style=for-the-badge" alt="305例全量在线目录" />
  </a>
</p>

> **🌐 在线交互入口与汇报材料一键下载**
> - **R3-Fusion 机制流程与核心双基准汇报 Slides**：[在线 HTML](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/v3_fusion_pure194_slides.html) · [矢量 PDF](slides/v3_fusion_pure194_slides.pdf) · [可编辑 PPTX](slides/v3_fusion_pure194_slides.pptx) · [MIPLIB-NL 单页精简 PDF](slides/miplib194_summary_slide.pdf) / [PPTX](slides/miplib194_summary_slide.pptx) · [Nature 规范矢量流程图 SVG](slides/v3_fusion_nature_schematic.svg)
> - **7 大优化建模基准（共 776 题）统一评测 Slides**：[在线 HTML](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/multi_benchmarks_7sets_slides.html) · [矢量 PDF](slides/multi_benchmarks_7sets_slides.pdf) · [可编辑 PPTX](slides/multi_benchmarks_7sets_slides.pptx) · **[776 题开源原题 ID 与逐题得分总对照表 CSV](data/benchmarks_7sets_index.csv)**
> - **推理强度消融与 Token 效率分析 Slides**：[在线 HTML](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/rag_capability_and_token_slides.html) · [矢量 PDF](slides/rag_capability_and_token_slides.pdf) · [可编辑 PPTX](slides/rag_capability_and_token_slides.pptx)
> - **语料库交互主页与 305 例目录**：[构建与基础评测主页](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/) · [High 档神经符号迭代交互页](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html) · [305 例全量在线检索目录](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html)

---

## 📌 项目简介

本项目面向大规模 **LP/MILP 数学优化自动建模**，包含两部分核心内容：

1. **305 例五要素结构化参考案例库（`data/`）与双通道检索重排器（`retriever/`）**：
   - 采自 11 个主流优化求解器/建模官方示例库（GAMS、GAMSPy、Gurobi、IBM DOcplex、PySCIPOpt、Pyomo、JuMP、Google OR-Tools、PuLP、`python-mip`）+ `FrontierOR` 运筹学期刊论文库 + `MIPLIB-NL` 互斥训练分片。
   - 全部案例具备结构化五要素（Sets / Parameters / Variables / Objective / Constraints）、机制级易错建模护栏（`pitfalls_v3.json`）、100% 索引化代数模型，以及经原框架与 `SciPy/HiGHS` 双求解器精确等价核验的纯函数沙盒代码 `def build_model():`。
2. **R3-Fusion（`v4_2/`）互补双分支神经符号建模与无真值盲审仲裁框架**：
   - 在原版 R3 整案检索重排之上，构建**左路互补增强分支（`NS`）**与**右路稳健整案保底分支（`R2`）**，并在严格零接触测试集真值的条件下通过沙盒盲审仲裁与 `frozen.json` SHA-256 哈希锁定最终选解：
     - **左路 `NS`（新机制）**：Top-1 整案数值脱敏骨架引导的 **`3+k` 五要素分步任务拆分**（`r3_split.py`，异常时平滑回退 `JOINT`）→ **机制覆盖门控局部检索**（`r3_coverage.py`，仅对整案未覆盖机制按需补充 $\le 3$ 条脱敏片段）→ **确定性推导与一致性门控五要素补全**（`planner.py` / `consistency.py`，补齐辅助变量与 Big-M）→ 联合代码生成与反例语义纠错。
     - **右路 `R2`（原版整案保底）**：纯原版整案 + 机制级易错标签（隔离前置拆分噪声）→ 构建恢复 + 单调 CEGAR 反例门控。
     - **无真值盲审仲裁（`r3_pair.py` / `r3_arbitrate.py`）**：注入公共易错点与连续/整数变量域统计，在沙盒内编写 `audit_pair()` 对两路候选解做数值对比核验；全部题目先写入 `frozen.json` SHA-256 摘要，随后才读取金标判分。

---

## 🖼️ 核心机制流程与实验结果 Slides 展示

### 1. R3-Fusion 互补双分支机制流程图
> 下载源文件：[矢量流程图 SVG](slides/v3_fusion_nature_schematic.svg) · [3 页完整汇报 PPTX](slides/v3_fusion_pure194_slides.pptx) · [3 页完整汇报 PDF](slides/v3_fusion_pure194_slides.pdf)

<p align="center">
  <img src="slides/images/r3_fusion_slide_1_flowchart.png" alt="R3-Fusion Mechanism Flowchart" width="100%" />
</p>

### 2. MIPLIB-NL（全集 194 题）评测结果：Low 档 vs 关闭思考链（Disabled）
> 下载单页 Slide：[PPTX](slides/miplib194_summary_slide.pptx) · [PDF](slides/miplib194_summary_slide.pdf) · 详细数据与逐题评分：[low 报告](results/miplib194_low/README.md) · [disabled 报告](results/miplib194_disabled/README.md)

<p align="center">
  <img src="slides/images/r3_fusion_slide_3_miplib194.png" alt="MIPLIB-NL 194 Low vs Disabled Summary" width="100%" />
</p>

### 3. 新建纯净样本外基准（IndustryOR-81 + MAMO ComplexLP-113 = 194 题，0% 重叠）评测结果
> 详细数据报告：[low 报告](results/pure194_out_of_sample/low_README.md) · [disabled 报告](results/pure194_out_of_sample/disabled_README.md)

<p align="center">
  <img src="slides/images/r3_fusion_slide_2_pure194.png" alt="Out-of-Sample Pure-194 Low vs Disabled Summary" width="100%" />
</p>

### 4. 7 大优化建模基准（共 776 题）多基准横向评测总览
> 下载源文件：[2 页多基准汇总 PPTX](slides/multi_benchmarks_7sets_slides.pptx) · [2 页多基准汇总 PDF](slides/multi_benchmarks_7sets_slides.pdf) · 详细数据报告：[7 基准评测报告](results/multi_benchmarks_7sets/README.md)

<p align="center">
  <img src="slides/images/multi_7sets_slide_1_low.png" alt="7 Benchmarks 776 Problems Low Effort Summary" width="100%" />
</p>
<p align="center">
  <img src="slides/images/multi_7sets_slide_2_disabled.png" alt="7 Benchmarks Disabled Effort Summary" width="100%" />
</p>

<details>
<summary><b>📂 点击展开：模型推理强度三档消融与 Token / 成本效率分析 Slides（3 页）</b></summary>
<br/>
<p>下载源文件：<a href="slides/rag_capability_and_token_slides.pptx">可编辑 PPTX</a> · <a href="slides/rag_capability_and_token_slides.pdf">矢量 PDF</a></p>
<p align="center">
  <img src="slides/images/capability_token_slide_1.png" alt="Capability Slide 1" width="100%" />
</p>
<p align="center">
  <img src="slides/images/capability_token_slide_2.png" alt="Capability Slide 2" width="100%" />
</p>
<p align="center">
  <img src="slides/images/capability_token_slide_3.png" alt="Capability Slide 3" width="100%" />
</p>
</details>

---

## 📊 核心实验结论摘要

统一使用 `DeepSeek V4.1 Flash`（`deepseek-v4.1-flash-1017`）、单次 `SciPy/HiGHS` 求解时间上限 **1 小时（`3600s`）**、严格盲态哈希锁定（`frozen.json`）：

1. **模型推理能力越弱（从 `low` 到关闭思考链 `disabled`），外置检索与神经符号拆分补全机制的增益越显著**：
   - **`MIPLIB-NL`（全集 194 题）**：`low` 档从无 RAG `65 / 194 (33.51%)` → 基础五要素 RAG `70 / 194 (36.08%)` → 完整新方案 **`86 / 194 (44.33%, +21 题)`**（去同族 176 题跨族子集达 **`71 / 176 = 40.34%`**）；关闭思考链（`disabled`，0 思考 Token）后无 RAG 跌至 `18 / 194 (9.28%)`，基础五要素 RAG 为 `31 / 194 (15.98%)`，完整新方案跃升至 **`66 / 194 (34.02%, +48 题)`**，零思考追平 `low` 档无 RAG 基线。
   - **样本外纯净基准（`IndustryOR-81` + `MAMO ComplexLP-113` = 194 题，与检索库 0% 重叠）**：完整新方案相对无 RAG 的净提升从 `low` 档的 **`+12 题`**（`158 → 170 / 194`，`81.44% → 87.63%`）放大近 3 倍至 `disabled` 档的 **`+34 题`**（`113 → 147 / 194`，`58.25% → 75.77%`）。
2. **7 大基准（共 776 题）`Low` 档与 `Disabled` 档 100% 全量横向验证**：

| 思考档位（7 大基准共 776 题全量汇总） | 1. 无 RAG | 2. 基础五要素 RAG | 3. 完整新方案 (`R3-Fusion`) | 较无 RAG 净提升 | 较基础五要素 RAG 净提升 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`low` 档**（开启思考链） | `466 / 776` (`60.05%`) | `481 / 776` (`61.98%`) | **`528 / 776` (`68.04%`)** | **`+62 题` (`+7.99 pp`)** | **`+47 题` (`+6.06 pp`)** |
| **`disabled` 档**（关闭思考链 · 0 思考 Token） | `357 / 776` (`46.01%`) | `377 / 776` (`48.58%`) | **`485 / 776` (`62.50%`)** | **`+128 题` (`+16.49 pp`)** | **`+108 题` (`+13.92 pp`)** |

   - 在 `low` 档全量 **776 题**（`MIPLIB-NL 194`、`OptMath 194`、`MAMO ComplexLP 113`、`IndustryOR 81`、`OptiBench-Sep 77`、`LogiOR 76`、`OR-Bench 41`）上，总准确率从无 RAG **`466 / 776 (60.05%)`** → 基础五要素 RAG **`481 / 776 (61.98%)`** → 完整新方案 **`528 / 776 (68.04%, 净增 +62 题)`**；其中在 312 道跨文件多表工业难题上从 `34.29%` 大幅提升至 **`49.04% (+46 题)`**。
   - 在关闭思考链（`disabled`，`0` 思考 Token）全量 **776 题**上，7 / 7 全部基准一致显著正向增长：总准确率从无 RAG **`357 / 776 (46.01%)`** → 基础五要素 RAG **`377 / 776 (48.58%, 仅 +20 题)`** → 完整新方案 **`485 / 776 (62.50%, 净增 +128 题 / +16.49 pp，较基础五要素 RAG 再净增 +108 题)`**。**零思考 Token 下的完整新方案总分（`62.50%`）直接反超了开启 `low` 思考链的无 RAG（`60.05%`）与基础五要素 RAG（`61.98%`）**；其中原本在 `low` 档看似饱和的 `LogiOR` 在关闭思考链后无 RAG 跌至 `33 / 76 (43.42%)`，完整新方案零退化净救回 `+19 题` 至 **`52 / 76 (68.42%)`**，精确追平 `low` 档。

<details>
<summary><b>📂 点击展开：早期 MIPLIB-NL (High 档 · 思考强度 high) 消融阶梯参考（69 → 82 → 87 → 88 → 92）</b></summary>
<br/>

详见在线交互分析页 <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html"><b>ablation.html</b></a>：

| 实验组别与方法（`reasoning_effort = "high"`） | 候选预算 | 正确题数 / 194 | 准确率 | 相对 `no_rag` ($\Delta$ / 双侧 $p$) | 相对原 `v3_rag` ($\Delta$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 0. `no_rag` 无检索基线 | `k=1` | 69 | 35.57% | — | -13 |
| 1. 基础五要素 RAG（`v3_rag`） | `k=1` | 82 | 42.27% | `+13` ($0.0106$) | — |
| 2. 基础 RAG + 单模型反例纠错（`+NS`） | `k=1` | 83 | 42.78% | `+14` ($0.0066$) | `+1` |
| 3. 基础 RAG + 机制级易错标签（`+Pitfalls`） | `k=1` | 87 | 44.85% | `+18` ($0.00091$) | `+5` |
| 4. R2：易错标签 + CEGAR 严格门控 + 构建恢复 | `k=1` | 88 | 45.36% | `+19` ($0.00055$) | `+6` |
| 5. R3：无真值双候选神经符号对比仲裁 | `k=2` | **92** | **47.42%** | **`+23`** ($5.65\times 10^{-6}$) | **`+10`** ($0.0063$) |

</details>

---

## 📁 仓库目录结构

```text
├── v4_2/                             # 🚀 R3-Fusion 互补双分支神经符号建模核心代码库
│   ├── r3_fusion.py                  # 主入口：互补双分支建模 + 无真值融合盲审 (--preset v3)
│   ├── v3_rag.py                     # 对照入口：独立版基础五要素整案 RAG 运行器
│   ├── no_rag.py                     # 对照入口：盲态零检索基线运行器
│   ├── orig_r3.py                    # 对照入口：原版 R3 双路运行器
│   ├── r3_split.py                   # Top-1 脱敏骨架引导的 3+k 五要素分步任务拆分与安全校验
│   ├── r3_coverage.py                # 机制级整案覆盖判定与按需局部检索门控 (targeted)
│   ├── planner.py / consistency.py   # 确定性推导与一致性门控五要素循环补全 (gated)
│   ├── r3_branches.py                # NS 与 R2 双分支执行、构建恢复与单调 CEGAR 校验
│   ├── r3_pair.py / r3_arbitrate.py  # 注入易错点与连续/整数变量域的沙盒盲审对比仲裁
│   ├── r3_diagnose.py                # 冻结后（Post-Freeze）离线错误归因诊断工具
│   ├── R3_FUSION.md                  # R3-Fusion 完整机制说明与消融矩阵文档
│   └── tests/                        # 单元测试套件（分步拆分、覆盖门控、盲审卫生、回退保护等）
├── data/                             # 📚 305 例五要素语料库主体、预计算检索索引与 776 题基准对照表
│   ├── benchmarks_7sets_index.csv    # 7 大基准共 776 题开源原题 ID、金标真值、路径与 6 组得分总对照表
│   ├── corpus_v3.jsonl               # 305 例完整三段文本、五要素、双求解器核验证书
│   ├── pitfalls_v3.json              # 305 例机制级易错建模护栏标签（modeling_pitfalls）
│   ├── documents_v3.json             # 检索端五要素结构化文档与归一化字段
│   ├── index_five_elements/          # 预计算 BGE-M3 五字段稠密向量矩阵 5 × (305, 1024)
│   └── cases/<case_id>/              # 全部 305 例独立案例包（外置 CSV、manifest.json、build_model.py）
├── v3_miplib_high/                   # MIPLIB-NL (194 题) 输入、外置表压缩包 (miplib_public_194.tar.xz) 与求解运行时
├── v3_neuro_symbolic/                # 可执行反例审计沙盒运行时（verifier / audit_worker / CEGAR）
├── v3_cross_benchmarks/optmath/      # OptMath (194 题) 评测工作区输入
├── v3_avail_benchmarks/              # IndustryOR (纯净 81 题) 与 MAMO ComplexLP (纯净 113 题) 评测工作区输入
├── v3_hard_benchmarks/               # OptiBench-Sep (77 题)、LogiOR (76 题)、OR-Bench (41 题) 输入与外置表
├── slides/                           # 🖼️ 汇报 Slides（PPTX / 矢量 PDF / 在线 HTML / SVG / 高清预览 PNG）
├── results/                          # 📈 各基准盲测核验汇总报告、comparison_summary.json 与逐题 scores.csv
├── scripts/setup_benchmarks.py       # 一键解压外置表并做 776 题 + 全量外置表 SHA-256 完整性预检
├── requirements.txt                  # 极简运行依赖（numpy / scipy / tokenizers）
├── retriever/                        # 独立轻量五要素双通道 RRF 检索与沙盒评估管线
├── index.html / ablation.html / catalog.html # GitHub Pages 静态交互门户页面
```

---

## 🚀 快速复现指南（开箱即用 + 776 题开源对照表）

### 0. 开源数据集 776 题映射对照表与环境预检

- **如果只需按表从原始开源数据集筛选题目或逐题核对结果**：直接查看 [`data/benchmarks_7sets_index.csv`](data/benchmarks_7sets_index.csv)（共 776 行，包含每道题所属基准、开源上游仓库链接、原始题目 ID `upstream_orig_id` / 行号、题面 SHA-256、金标最优值 `gold_objective`，以及 `low` / `disabled` 两档共 6 组实验的逐题 `0/1` 结果）。
- **直接在本仓库一键复现**：7 大基准全部 776 题输入与外置表均已内置于仓库（其中 `MIPLIB-NL` 的 1,088 个外置 CSV/JSON 表无损压缩于 `v3_miplib_high/miplib_public_194.tar.xz`，首次运行评测或执行下方预检脚本时自动解压并完成 SHA-256 校验）：

```bash
pip install -r requirements.txt
python scripts/setup_benchmarks.py
```

### 1. 运行 R3-Fusion（`--preset v3`）及三组基线对照

通过环境变量传入 API Key（切勿硬编码写入仓库）：

```bash
export MAAS_API_KEY="your_api_key_here"

# 1) 无 RAG 基线（记录一次直出 init_correct 与 1 次构建修复 correct）
python -m v4_2.no_rag --benchmark miplib --effort low --workers 40 --solver-limit 3600 --out outputs/miplib_low/no_rag

# 2) 基础五要素整案 RAG 基线
python -m v4_2.v3_rag --benchmark miplib --effort low --workers 40 --solver-limit 3600 --out outputs/miplib_low/v3_rag

# 3) 完整定稿新方案 R3-Fusion (--preset v3)
python -m v4_2.r3_fusion --preset v3 --benchmark miplib --effort low --workers 40 --solver-limit 3600 --out outputs/miplib_low/v3_fusion
```

切换关闭思考链仅需将 `--effort low` 改为 `--effort disabled`；切换其他基准仅需将 `--benchmark` 设为 `optmath`、`optibench_sep`、`logior`、`orbench`、`industryor_pure_81` 或 `mamo_complexlp_pure_113`。

### 2. 直接加载 305 例五要素语料库

```python
import json, sys
sys.path.insert(0, "retriever")

docs = json.load(open("data/documents_v3.json", encoding="utf-8"))
print(f"Loaded {len(docs)} verified five-element LP/MILP cases")  # 305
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

## 📄 许可说明

各案例均保留原始公开来源元数据（`source_dataset`、`source_url`、`license`），仅用于学术研究与基准评测。
