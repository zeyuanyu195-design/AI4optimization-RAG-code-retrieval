# AI4optimization: 305-Case Five-Element LP/MILP RAG Reference Library & R3-Fusion Neuro-Symbolic Modeling Pipeline

<p align="left">
  <a href="USAGE.md">
    <img src="https://img.shields.io/badge/%F0%9F%93%96_%E5%AE%8C%E6%95%B4%E4%BD%BF%E7%94%A8%E4%B8%8E%E5%A4%8D%E7%8E%B0%E6%89%8B%E5%86%8C-USAGE.md_(CLI_%2B_vLLM_%2B_%E6%B6%88%E8%9E%8D)-0f172a?style=for-the-badge" alt="完整使用与复现手册" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/v3_fusion_pure194_slides.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%8E%AF_R3--Fusion_%E6%B1%87%E6%8A%A5_Slides-%E6%9C%BA%E5%88%B6%E6%B5%81%E7%A8%8B%E4%B8%8E%E5%8F%8C%E5%9F%BA%E5%87%86%E7%BB%93%E6%9E%9C-0f766e?style=for-the-badge" alt="R3-Fusion Slides" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/multi_benchmarks_7sets_slides.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%88_7_%E5%A4%A7%E5%9F%BA%E5%87%86_776_%E9%A2%98%E6%80%BB%E8%A7%88-Low_%E4%B8%8E_Disabled_%E5%AF%B9%E6%AF%94-1d4ed8?style=for-the-badge" alt="7 Benchmarks Slides" />
  </a>
  <a href="slides/qwen3_8b_r3_fusion_slides.pdf">
    <img src="https://img.shields.io/badge/%F0%9F%A4%96_Qwen3--8B_%E8%B7%A8%E6%A8%A1%E5%9E%8B%E8%AF%84%E6%B5%8B-465_%E9%A2%98_Slides_(PDF_%2F_PPTX)-b45309?style=for-the-badge" alt="Qwen3-8B Slides" />
  </a>
  <a href="slides/ablation_271_3layers_9modules.pdf">
    <img src="https://img.shields.io/badge/%F0%9F%A7%A9_3_%E5%B1%82_9_%E6%A8%A1%E5%9D%97%E6%B6%88%E8%9E%8D-542_%E8%AF%84%E6%B5%8B%E5%AF%B9_PDF-7c3aed?style=for-the-badge" alt="3层9模块消融PDF" />
  </a>
  <a href="https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%93%9A_305%E4%BE%8B%E5%85%A8%E9%87%8F%E7%9B%AE%E5%BD%95-%E5%9C%A8%E7%BA%BF%E6%A3%80%E7%B4%A2%E6%A8%A1%E5%9E%8B%E4%B8%8E%E6%B2%99%E7%9B%92%E4%BB%A3%E7%A0%81-059669?style=for-the-badge" alt="305例全量在线目录" />
  </a>
</p>

> **🌐 在线交互入口、完整使用手册与汇报材料一键下载**
> - **多模型 × 六方法统一对比评测指南（供复现 `原生无 RAG`、`ORLM-COPT`、`OptiTree`、`ReLoop`、`SAC-Opt`、`AutoFormulator`、`R3-Fusion` 及 `566` 题净集 / `Lit-Hard-100`）**：**[ccfa_baselines/README.md（含 `Llama-3.1-8B-Instruct`、`ORLM-LLaMA-3-8B`、`Qwen3` 一键 `vLLM` 命令）](ccfa_baselines/README.md)**
> - **完整复现与消融使用说明**：**[USAGE.md（环境安装、8 大基准 876 题初始化、云端 API 与本地 vLLM 调用、3 层 9 模块消融 CLI 全表）](USAGE.md)**
> - **`Qwen3-8B` 六方法 × 六基准全量横向评测（剔除 16 道原题存疑后 `566` 题净集，`Low` 档 `R3-Fusion` 达 `55.7%` 居首）**：[566 题净集统一对比图 PDF](slides/fig_qwen3_6benchmarks_566.pdf) · [566 题净集 PNG](slides/fig_qwen3_6benchmarks_566.png) · [566 题汇总 CSV](results/qwen3_8b_6benchmarks/qwen3_8b_6benchmarks_566.csv) · [ReSocratic-605 重合与金标核验报告](results/qwen3_8b_6benchmarks/resocratic_605_overlap_audit.md)
> - **开源小模型 `Qwen3-8B` 公平口径与全量审阅修正（3 大零重叠基准 271 题，`Low` 档突破 `50.55%`）**：[三基准双档对比图 PDF](slides/fig1_qwen3_271_fair_relaxed.pdf) · [改进前后总对比图 PDF](slides/fig2_qwen3_271_before_vs_after.pdf) · [详细报告与 CSV](results/qwen3_8b_relaxed_271/README.md)
> - **开源小模型 `Qwen3-8B` vs `DeepSeek V4.1 Flash`（4 大基准 465 题）汇报 Slides**：[矢量 PDF](slides/qwen3_8b_r3_fusion_slides.pdf) · [可编辑 PPTX](slides/qwen3_8b_r3_fusion_slides.pptx) · [详细报告与 CSV](results/qwen3_8b_4benchmarks/README.md)
> - **3 层 9 模块完整消融实验（271 题 × 双思考档 = 542 评测对）汇报 PDF**：[3 页精简矢量 PDF](slides/ablation_271_3layers_9modules.pdf) · [详细报告与 CSV](results/ablation_271_3layers_9modules/README.md)
> - **7 大优化建模基准（共 776 题）统一评测 Slides**：[在线 HTML](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/multi_benchmarks_7sets_slides.html) · [矢量 PDF](slides/multi_benchmarks_7sets_slides.pdf) · [可编辑 PPTX](slides/multi_benchmarks_7sets_slides.pptx) · **[776 题开源原题 ID 与逐题得分总对照表 CSV](data/benchmarks_7sets_index.csv)**
> - **R3-Fusion 机制流程与核心双基准汇报 Slides**：[在线 HTML](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/slides/v3_fusion_pure194_slides.html) · [矢量 PDF](slides/v3_fusion_pure194_slides.pdf) · [可编辑 PPTX](slides/v3_fusion_pure194_slides.pptx) · [Nature 规范矢量流程图 SVG](slides/v3_fusion_nature_schematic.svg)
> - **语料库交互主页与 305 例目录**：[构建与基础评测主页](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/) · [早期 High 档迭代交互页](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/ablation.html) · [305 例全量在线检索目录](https://zeyuanyu195-design.github.io/AI4optimization-RAG-code-retrieval/catalog.html)

---

## 📌 项目简介

本项目面向大规模 **LP/MILP 数学优化自动建模**，包含两部分核心内容：

1. **305 例五要素结构化参考案例库（`data/`）与双通道检索重排器（`retriever/`）**：
   - 采自 11 个主流优化求解器/建模官方示例库（GAMS、GAMSPy、Gurobi、IBM DOcplex、PySCIPOpt、Pyomo、JuMP、Google OR-Tools、PuLP、`python-mip`）+ `FrontierOR` 运筹学期刊论文库 + `MIPLIB-NL` 互斥训练分片。
   - 全部案例具备结构化五要素（Sets / Parameters / Variables / Objective / Constraints）、机制级易错建模护栏（`pitfalls_v3.json`）、100% 索引化代数模型，以及经原框架与 `SciPy/HiGHS` 双求解器精确等价核验的纯函数沙盒代码 `def build_model():`。
2. **R3-Fusion（`v4_2/`，3 层 9 模块）检索增强神经符号建模与无真值盲审仲裁框架**：
   - **第一层：知识获取（`L1`）** —— `M1` 305 例五要素双核验案例库 + `M2` 五要素稠密/稀疏双通道混合检索与大模型选择性重排。
   - **第二层：结构化数学建模（`L2`）** —— `M4` Top-1 整案数值脱敏骨架与易错点引导 + `M3` `3+k` 五要素分步子任务拆解（异常平滑回退 `JOINT`）+ `M5` 机制缺口门控局部子任务检索（仅对整案未覆盖机制按需补充 $\le 3$ 条片段）+ `M6` 确定性规则推导与 2 轮一致性门控计划补全（补齐辅助变量与每行紧致 Big-M）。
   - **第三层：验证与决策（`L3`）** —— `M8` 互补双路分工（左路 `NS` 执行结构化计划深度建模，右路 `R2` 保持纯原版整案+易错护栏隔离前置规划噪声）+ `M7` 单路 `SciPy/HiGHS` 沙盒构建修复与神经符号反例验证 + `M9` 注入领域易错点与连续/整数变量域统计的 `audit_pair()` 盲审对比仲裁；全部题目先写入 `frozen.json` SHA-256 摘要，随后才读取金标判分。

---

## 📊 核心实验结果总览（纯净单轮直出基线口径）

所有实验统一遵循**纯净单轮直出基线归因规范**：`1. 无 RAG` 与 `2. 基础五要素 RAG`（`Only-L1`）均严格采用**单轮直出首解**（不含任何 R3 修复机制），单次 `SciPy/HiGHS` 求解时间上限 **3600 秒**，判分前通过 `frozen.json` 执行 SHA-256 哈希锁定。

### 1. 跨模型能力梯度验证：开源 `Qwen3-8B`（本地 `vLLM`）vs 云端 `DeepSeek V4.1 Flash`（4 大样本外零重叠基准共 465 题）

测试集覆盖 `OptiBench-Sep`（77 题）+ `IndustryOR` 纯净集（81 题）+ `MAMO ComplexLP` 纯净集（113 题）+ `MIPLIB-NL`（194 题）= **465 题**（详细分项见 [`results/qwen3_8b_4benchmarks/README.md`](results/qwen3_8b_4benchmarks/README.md)）：

| 模型与思考档位（由弱到强排序） | 1. 无 RAG | 2. 基础五要素 RAG | 3. 完整新方案 `R3-Fusion` | 较无 RAG 净提升（题数 / 百分点 / 倍数） | 较基础 RAG 净提升 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`Qwen3-8B` (`Disabled` · 0 思考 Token)** | `6 / 465 (1.29%)` | `76 / 465 (16.34%)` | **`106 / 465 (22.80%)`** | **`+100 题` / `+21.51%` / `17.67×`** | **`+30 题` (`+6.45%`)** |
| **`Qwen3-8B` (`Low` · 低预算思考链)** | `31 / 465 (6.67%)` | `82 / 465 (17.63%)` | **`147 / 465 (31.61%)`** | **`+116 题` / `+24.95%` / `4.74×`** | **`+65 题` (`+13.98%`)** |
| **`DeepSeek V4.1 Flash` (`Disabled` · 0 思考 Token)** | `168 / 465 (36.13%)` | `182 / 465 (39.14%)` | **`265 / 465 (56.99%)`** | **`+97 题` / `+20.86%` / `1.58×`** | **`+83 题` (`+17.85%`)** |
| **`DeepSeek V4.1 Flash` (`Low` · 开启思考链)** | `255 / 465 (54.84%)` | `264 / 465 (56.77%)` | **`307 / 465 (66.02%)`** | **`+52 题` / `+11.18%` / `1.20×`** | **`+43 题` (`+9.25%`)** |

> 下载汇报材料：[4 页可编辑 PPTX](slides/qwen3_8b_r3_fusion_slides.pptx) · [4 页矢量 PDF](slides/qwen3_8b_r3_fusion_slides.pdf) · [图 1 矢量 SVG](slides/fig1_qwen3_8b_4benchmarks.svg) · [图 2 矢量 SVG](slides/fig2_cross_model_scaling.svg)

<p align="center">
  <img src="slides/images/qwen3_8b_slide_2.png" alt="Qwen3-8B 4 Benchmarks Results" width="49%" />
  <img src="slides/images/qwen3_8b_slide_3.png" alt="Cross-Model Scaling Qwen3-8B vs DeepSeek" width="49%" />
</p>

#### 1b. `Qwen3-8B` 公平原生无 RAG 口径与全量审阅修正（3 大零重叠快速基准共 271 题）

针对开源小模型在自定义 AST 沙盒与过短思考预算下的失配问题，将 `1. 无 RAG` 完全放开为**原生标准 Python 求解器脚本**（支持 `scipy.optimize`、`pulp`、`highspy`、`pandas`、`numpy`，仅比对最终目标值与不可行状态），同时为有 RAG 流程开启 **`--sandbox relaxed`**（放开非安全 Python 语法禁令，统一 `Low` 档 `2560` 思考上限，并补齐 `L2` 约束族 `100%` 覆盖完整性回退、`fixed_cost_question` 补全门控、主路对称 `M7 recheck` 与 `M9` 正反双向反例证据一致性，详见 [`results/qwen3_8b_relaxed_271/README.md`](results/qwen3_8b_relaxed_271/README.md)）：

| 思考档位（`OptiBench-Sep 77` + `IndustryOR 81` + `MAMO ComplexLP 113` = **271 题**） | 1. 原生无 RAG（仅比对目标值） | 2. 基础五要素 RAG（放宽沙盒单通） | 3. `R3-Fusion`（旧版 → 最终审阅修正版） | 较同预算原生无 RAG 净提升 | 较基础五要素 RAG 净提升 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`Qwen3-8B` (`Disabled` · 关闭思考链)** | `52 / 271 (19.19%)` | `78 / 271 (28.78%)` | `93 →` **`100 / 271 (36.90%)`** (`+7`) | **`+48 题` (`+17.71 pp`)** | **`+22 题` (`+8.12 pp`)** |
| **`Qwen3-8B` (`Low` · 统一 2560 思考预算)** | `93 / 271 (34.32%)` | `94 / 271 (34.69%)` | `119 →` **`137 / 271 (50.55%)`** (`+18`) | **`+44 题` (`+16.23 pp`)** | **`+43 题` (`+15.87 pp`)** |

> 下载图表与明细：[三基准双档对比图 PDF](slides/fig1_qwen3_271_fair_relaxed.pdf) · [矢量 SVG](slides/fig1_qwen3_271_fair_relaxed.svg) · [改进前后总对比图 PDF](slides/fig2_qwen3_271_before_vs_after.pdf) · [矢量 SVG](slides/fig2_qwen3_271_before_vs_after.svg) · [结构化汇总 CSV](results/qwen3_8b_relaxed_271/qwen3_8b_271_before_after.csv)

<p align="center">
  <img src="slides/fig1_qwen3_271_fair_relaxed.png" alt="Qwen3-8B 271 Fair & Hardened Results" width="49%" />
  <img src="slides/fig2_qwen3_271_before_vs_after.png" alt="Qwen3-8B 271 Before vs After Improvements" width="49%" />
</p>

### 2. 3 层 9 模块全量消融实验（271 题 × `Low` & `Disabled` 双档 = 542 评测对）

在 `OptiBench-Sep`（77 题）+ `IndustryOR`（81 题）+ `MAMO ComplexLP`（113 题）= **271 题**（0% 语料重叠、零求解超时）上检验三层递进与全部 9 个模块单拆贡献（详细统计与 McNemar 检验见 [`results/ablation_271_3layers_9modules/README.md`](results/ablation_271_3layers_9modules/README.md)）：

- **三层单调递进（542 评测对合计）**：`无 RAG 340 (62.73%)` → `Only-L1 345 (63.65%)` → `Only-L2 392 (72.32%)` → `L1+L2 398 (73.43%)` → **`Full (M1–M9) 420 / 542 (77.49%)`**（较无 RAG 净增 **`+80 题`**，较 `Only-L1` 净增 **`+75 题`**；其中 `Low` 档加入第三层实现 `-9 / +0` 零误伤纯增益，$p = 0.0039$）。
- **9 模块单拆全部正向贡献（`Full − Mi` 均低于完整方案 `420/542`）**：`−M1 案例库 (-20)` > `−M8 双路分工 (-18)` > `−M7 神经符号验证 (-16)` > `−M2 五要素整案检索 (-11)` = `−M3 3+k 分步规划 (-11)` > `−M4 案例引导 (-9)` > `−M9 盲审仲裁 (-7)` > `−M5 局部检索 (-6)` > `−M6 计划补全 (-3)`。

> 下载汇报材料：[3 页消融实验矢量 PDF](slides/ablation_271_3layers_9modules.pdf) · [层级消融图 SVG](slides/fig_abl1_layer_progression.svg) · [九模块单拆图 SVG](slides/fig_abl2_module_drop_542.svg)

<p align="center">
  <img src="slides/images/ablation_271_slide_1.png" alt="3-Layer Progression Ablation" width="49%" />
  <img src="slides/images/ablation_271_slide_2.png" alt="9-Module Leave-One-Out Impact" width="49%" />
</p>

### 3. 7 大优化建模基准（共 776 题）全量横向评测

| 思考档位（7 大基准共 776 题全量汇总，`DeepSeek V4.1 Flash`） | 1. 无 RAG | 2. 基础五要素 RAG | 3. 完整新方案 `R3-Fusion` | 较无 RAG 净提升 | 较基础五要素 RAG 净提升 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`low` 档**（开启思考链） | `466 / 776` (`60.05%`) | `481 / 776` (`61.98%)` | **`528 / 776` (`68.04%`)** | **`+62 题` (`+7.99 pp`)** | **`+47 题` (`+6.06 pp`)** |
| **`disabled` 档**（关闭思考链 · 0 思考 Token） | `357 / 776` (`46.01%`) | `377 / 776` (`48.58%`) | **`485 / 776` (`62.50%`)** | **`+128 题` (`+16.49 pp`)** | **`+108 题` (`+13.92 pp`)** |

<p align="center">
  <img src="slides/images/r3_fusion_slide_1_flowchart.png" alt="R3-Fusion Mechanism Flowchart" width="100%" />
</p>
<p align="center">
  <img src="slides/images/multi_7sets_slide_1_low.png" alt="7 Benchmarks 776 Problems Low Effort Summary" width="49%" />
  <img src="slides/images/multi_7sets_slide_2_disabled.png" alt="7 Benchmarks Disabled Effort Summary" width="49%" />
</p>

---

## 🚀 快速开始与完整使用指南

更详细的分步教程、输出字段解释与故障排查请参阅 **[USAGE.md](USAGE.md)**。

### 1. 安装依赖与一键校验 7 大基准（776 题 + 全量外置表）

```bash
pip install -r requirements.txt
python scripts/setup_benchmarks.py
```

- 仓库已内置全部 7 大基准（`miplib`、`optmath`、`mamo_complexlp_pure_113`、`industryor_pure_81`、`optibench_sep`、`logior`、`orbench`）的题面、检索候选池与外置数据表（`MIPLIB-NL` 的 1,088 个外置表首次运行时自动从 `v3_miplib_high/miplib_public_194.tar.xz` 解压并做完整性校验）。
- 若需对照上游开源数据集原始题号或逐题核验得分，可直接查阅 [`data/benchmarks_7sets_index.csv`](data/benchmarks_7sets_index.csv)。

### 2. 运行三组主实验（云端 API 或本地 `vLLM`）

> **重要提示**：运行完整版 `R3-Fusion` **必须显式传入 `--preset v3`**（不传 `--preset v3` 时默认使用早期对称旧配置，不含脱敏骨架引导、机制覆盖门控、互补双路分工与融合盲审仲裁）。统计口径上，`no_rag` 与 `v3_rag` 统一读取 `summary.json` 中的单轮直出 **`init_correct`**，`r3_fusion` 读取 **`correct`**。

#### (a) 使用华为云 MaaS（`--provider maas`）或 DeepSeek 官方 API（`--provider deepseek`）
```bash
export MAAS_API_KEY="your_api_key_here"
# 如使用 DeepSeek 官方 API，改设 export DEEPSEEK_API_KEY="..." 并传 --provider deepseek

# 1) 无 RAG 基线（纯净单轮直出：统计 summary.json 中的 init_correct）
python -m v4_2.no_rag --benchmark miplib --effort low --workers 40 --solver-limit 3600 --out outputs/miplib_low/no_rag

# 2) 基础五要素整案 RAG 基线（Only-L1 纯净单轮直出：统计 summary.json 中的 init_correct）
python -m v4_2.v3_rag --benchmark miplib --effort low --workers 40 --solver-limit 3600 --out outputs/miplib_low/v3_rag

# 3) 完整定稿新方案 R3-Fusion（必须带 --preset v3：统计 summary.json 中的 correct）
python -m v4_2.r3_fusion --preset v3 --benchmark miplib --effort low --workers 40 --solver-limit 3600 --out outputs/miplib_low/v3_fusion
```

#### (b) 使用本地 `vLLM` 部署开源模型（如 `Qwen/Qwen3-8B`）
```bash
# 先启动本地 vLLM 服务:
# vllm serve Qwen/Qwen3-8B --dtype bfloat16 --max-model-len 36864 --port 8000

python -m v4_2.r3_fusion --preset v3 \
  --sandbox relaxed \
  --provider vllm \
  --base-url http://127.0.0.1:8000/v1 \
  --model Qwen/Qwen3-8B \
  --benchmark optibench_sep \
  --effort low \
  --workers 32 \
  --solver-limit 3600 \
  --out outputs/qwen3_8b_low/optibench_sep/v3_fusion
```

- 切换思考强度：`--effort low`（开启低预算思考链）或 `--effort disabled`（关闭思考链，0 思考 Token）。
- 单题快速冒烟：追加 `--cases industryor_11 industryor_12 --solver-limit 120 --workers 2`。
- 整案重排缓存复用：同模型同档位跑多组实验时追加 `--rerank-cache <已完成组目录>`。

### 3. 运行 3 层 9 模块消融实验与本地单元测试

所有单模块消融均可通过 CLI 参数一键切换（完整 15 组对照表见 **[USAGE.md 第六节](USAGE.md)**）：

```bash
# 示例 1: Full - M7（关闭单路神经符号验证）
python -m v4_2.r3_fusion --preset v3 --no-verify --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M7

# 示例 2: Full - M9（关闭双路盲审仲裁选择）
python -m v4_2.r3_fusion --preset v3 --selection no_arbitration --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M9

# 示例 3: Full - M3 / -M4 / -M5 / -M6
python -m v4_2.r3_fusion --preset v3 --planning joint --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M3
python -m v4_2.r3_fusion --preset v3 --planning split --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M4
python -m v4_2.r3_fusion --preset v3 --local-rag off --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M5
python -m v4_2.r3_fusion --preset v3 --completion off --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M6

# 示例 4: Full - M1（无案例库）与 Full - M2（无第一层整案检索，仅保留局部片段）
python -m v4_2.r3_fusion --whole-rag off --planning split --local-rag off --completion gated --branch-mode complementary --selection fusion --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M1
python -m v4_2.r3_fusion --whole-rag off --planning split --local-rag only --completion gated --branch-mode complementary --selection fusion --benchmark optibench_sep --effort disabled --out outputs/abl/minus_M2
```

运行离线单元测试（无需 API Key）：
```bash
python -B -m unittest discover -s v4_2/tests
python -B -m unittest v3_neuro_symbolic.test_blind_inputs
```

### 4. 直接加载 305 例五要素语料库

```python
import json

docs = json.load(open("data/documents_v3.json", encoding="utf-8"))
print(f"Loaded {len(docs)} verified five-element LP/MILP cases")  # 305
```

---

## 📁 仓库目录结构

```text
├── USAGE.md                          # 📖 完整安装、复现、本地 vLLM 部署与 3 层 9 模块消融手册
├── v4_2/                             # 🚀 R3-Fusion 检索增强神经符号建模核心代码库
│   ├── r3_fusion.py                  # 主入口：3 层 9 模块完整管线 (--preset v3) 及全量消融 CLI 开关
│   ├── v3_rag.py                     # 基线入口：第一层基础五要素整案 RAG 运行器
│   ├── no_rag.py                     # 基线入口：盲态零检索基线运行器
│   ├── orig_r3.py                    # 对照入口：早期原版 R3 双路运行器
│   ├── adapter.py                    # 模型传输层（支持 MaaS / DeepSeek / 本地 vLLM / OpenAI 兼容网关）与隔离沙盒评估
│   ├── r3_split.py                   # M4 脱敏骨架引导的 M3 (3+k) 五要素分步拆解与安全校验
│   ├── r3_coverage.py                # M5 机制级整案覆盖判定与按需局部检索门控 (targeted)
│   ├── planner.py / consistency.py   # M6 确定性推导与 2 轮一致性门控五要素计划补全 (gated)
│   ├── r3_branches.py                # M8 互补双路分工与 M7 单路神经符号验证/反例修复 (--verify / --no-verify)
│   ├── r3_pair.py / r3_arbitrate.py  # M9 注入易错点与变量域统计的沙盒盲审对比仲裁
│   ├── r3_diagnose.py                # 冻结后（Post-Freeze）独立离线错误归因诊断工具
│   ├── R3_FUSION.md                  # R3-Fusion 模块架构细节与设计边界说明
│   └── tests/                        # 18 个离线单元测试模块（109 项测试）
├── data/                             # 📚 305 例五要素语料库、预计算检索索引与 776 题基准对照表
│   ├── benchmarks_7sets_index.csv    # 7 大基准共 776 题开源原题 ID、金标真值与得分总对照表
│   ├── corpus_v3.jsonl               # 305 例完整三段文本、五要素、双求解器核验证书
│   ├── pitfalls_v3.json              # 305 例机制级易错建模护栏标签（modeling_pitfalls）
│   ├── documents_v3.json             # 检索端五要素结构化文档与归一化字段
│   ├── index_five_elements/          # 预计算 BGE-M3 五字段稠密向量矩阵 5 × (305, 1024)
│   └── cases/<case_id>/              # 全部 305 例独立案例包（外置 CSV、manifest.json、build_model.py）
├── v3_miplib_high/                   # MIPLIB-NL (194 题) 输入、外置表压缩包与隔离 HiGHS 求解运行时
├── v3_neuro_symbolic/                # 可执行反例审计沙盒运行时（verifier / audit_worker / CEGAR）
├── v3_cross_benchmarks/optmath/      # OptMath (194 题) 评测工作区输入
├── v3_avail_benchmarks/              # IndustryOR (纯净 81 题) 与 MAMO ComplexLP (纯净 113 题) 评测工作区输入
├── v3_hard_benchmarks/               # OptiBench-Sep (77 题)、LogiOR (76 题)、OR-Bench (41 题) 输入与外置表
├── results/                          # 📈 盲测汇总报告、comparison_summary.json 与逐题 scores.csv
│   ├── qwen3_8b_relaxed_271/         # 开源 Qwen3-8B 公平原生无 RAG 口径与全量审阅修正 271 题评测结果
│   ├── qwen3_8b_4benchmarks/         # 开源 Qwen3-8B vs DeepSeek V4.1 Flash 跨模型 465 题评测结果
│   ├── ablation_271_3layers_9modules/# 3 层 9 模块 271 题 × 双档 (542 评测对) 全量消融数据
│   ├── multi_benchmarks_7sets/       # 7 大基准（776 题）横向对比汇总与逐题评分
│   ├── miplib194_low/ & miplib194_disabled/
│   └── pure194_out_of_sample/
├── slides/                           # 🖼️ 汇报 Slides（可编辑 PPTX / 矢量 PDF / SVG / 高清预览 PNG）
├── scripts/setup_benchmarks.py       # 一键解压外置表并做 776 题 + 全量外置表完整性预检
├── requirements.txt                  # 极简运行依赖（numpy / scipy / tokenizers）
├── retriever/                        # 独立轻量五要素双通道 RRF 检索与沙盒评估管线
└── index.html / ablation.html / catalog.html # GitHub Pages 静态交互门户页面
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
