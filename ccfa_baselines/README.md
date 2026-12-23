# 多模型 × 六方法统一对比评测指南（`ccfa_baselines/`）

本目录提供与论文主表严格一致的 **6 种主流运筹自动建模方法 + `ORLM` 垂域微调专用模式** 的统一评测入口 [`ccfa_baselines/run_6methods.py`](run_6methods.py)，支持通过标准 `vLLM` OpenAI 兼容服务（`http://127.0.0.1:8000/v1`）或云端 API 测试任意开源模型（如 **`Llama-3.1-8B-Instruct`**、**`ORLM-LLaMA-3-8B`**、**`Qwen3-4B / 8B / 14B`**、**`Phi-4`**、**`OptMATH-Qwen2.5-7B`**）。

---

## 一、支持的方法清单（`--methods`）

| `--methods` 参数名 | 方法说明 | 运行依赖的求解器环境 |
| :--- | :--- | :--- |
| `native_no_rag` | **公平原生标准 Python 无 RAG 基线**：不限制代码结构与 AST，允许模型自由调用 `scipy.optimize`、`pulp`（CBC/HiGHS）、`highspy`、`pandas`、`numpy`，仅根据最终最优目标值或 `INFEASIBLE` 状态判分 | 开源免费（`scipy`、`pulp`、`highspy`） |
| `v3_fusion` | **本文完整方法 `R3-Fusion`**：自动启用 `--preset v3`（3 层 9 模块全开）与放宽沙盒 `AI4OPT_RELAXED_SANDBOX=1` | 开源免费（内置 `SciPy/HiGHS`，零许可证依赖） |
| `orlm_copt` | **`ORLM-LLaMA-3-8B` 官方 `coptpy` 微调模板基线**：严格采用杉数官方 `using coptpy` 提示词模板并自动捕获 `coptpy` 最优目标值与不可行状态 | 需 `pip install coptpy` |
| `optitree` | **OptiTree（NeurIPS 2025）**：官方预构建层次模板树（`vendor_optitree/tree_map/`）+ 最多 4 轮报错调试 | 需 `gurobipy` 及其有效许可证 |
| `reloop` | **ReLoop（NeurIPS 2026）**：官方 4 阶段建模 + L1 `Gurobi IIS` 冲突诊断重生成 + L2 `CPT/OPT` 参数扰动验证修复 | 需 `gurobipy` 及其有效许可证 |
| `sacopt` | **SAC-Opt（ICML 2026）**：模块化五步抽取 + 最多 5 轮反向语义锚点对齐更新 + 3 轮执行修复 | 需 `gurobipy` 及其有效许可证 |
| `autoformulator` | **AutoFormulator（ICML 2025）**：5 层在线蒙特卡洛树搜索（MCTS）形式化建模搜索 | 需 `gurobipy` 及其有效许可证 |
| `all6` | 快捷宏：一次性依次运行论文主表全部 6 个方法（`native_no_rag`、`v3_fusion`、`optitree`、`reloop`、`sacopt`、`autoformulator`） | `scipy`/`pulp`/`highspy` + `gurobipy` |

> **提示**：对于新增开源基座模型（如 `Llama-3.1-8B-Instruct`、`Qwen3-4B/14B`、`Phi-4`）的跨模型泛化实验，通常只需运行 **`--methods native_no_rag v3_fusion`**（全程仅需开源 `scipy/pulp/highspy`，无需安装商业 `gurobipy`）；测试 `ORLM-LLaMA-3-8B` 垂域微调模型时运行 **`--methods orlm_copt`** 即可。

---

## 二、环境安装与基准初始化（首次克隆执行一次）

```bash
git clone https://github.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval.git
cd AI4optimization-RAG-code-retrieval

# 1. 安装核心依赖 + 公平原生无 RAG 所需开源求解器
pip install -r requirements.txt
pip install pulp highspy pandas json_repair

# （可选）若需运行 OptiTree / ReLoop / SAC-Opt / AutoFormulator 四个外部对比方法：
# pip install gurobipy

# （可选）若需测试 CardinalOperations/ORLM-LLaMA-3-8B 垂域微调模型：
# pip install coptpy

# 2. 一键初始化并校验全部 8 大评测基准（共 876 题，含新增 lit_hard_100）
python scripts/setup_benchmarks.py
```

看到 `ALL READY: 876 problems across 8 benchmarks` 即表示全部数据表与沙盒环境校验通过。

---

## 三、测试集与一键套件说明（`--suite` / `--benchmarks`）

支持单测任意数据集，也支持直接用 `--suite` 一键跑满标准组合（默认单次求解时间上限均为 **`--solver-limit 3600`**，即 1 小时）：

- **`--suite clean566`（推荐主表口径，共 566 题）**：自动运行 6 大主实验基准，并自动剔除 `OptiBench-Sep` 中经 `ReSocratic-605` 审核确认存在原参考答案错误或无解冲突的 16 道“原题存疑”题（保留 `OptiBench-Sep` 61 题 + `IndustryOR` 81 题 + `MAMO ComplexLP` 113 题 + `LogiOR` 76 题 + `OR-Bench` 41 题 + `OptMATH` 194 题 = **566 题**）。
- **`--suite clean666`（共 666 题）**：在 `clean566` 基础上额外加入高难新基准 **`lit_hard_100`（100 题）**。
- **`--suite full582`（共 582 题）**：未剔除 16 道存疑题的原始 6 大基准全集。
- **单独指定数据集（`--benchmarks`）**：可选 `optibench_sep`、`industryor_pure_81`、`mamo_complexlp_pure_113`、`logior`、`orbench`、`optmath`、`lit_hard_100`、`miplib`（如需单独测 61 题净版 `optibench_sep`，加上 `--exclude-suspect-16` 即可）。

---

## 四、模型下载与测试命令示例（可直接复制运行）

### 场景 1：测试 `Llama-3.1-8B-Instruct`（跨家族开源通用基座）

**模型下载链接**：
- 国内魔搭免门禁高速直下（推荐）：https://modelscope.cn/models/LLM-Research/Meta-Llama-3.1-8B-Instruct
- Hugging Face 免门禁镜像：https://huggingface.co/NousResearch/Meta-Llama-3.1-8B-Instruct
- Meta 官方 HF 仓库：https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct

**第 1 步：启动 `vLLM` 服务**
```bash
vllm serve /path/to/Meta-Llama-3.1-8B-Instruct \
  --served-model-name meta-llama/Llama-3.1-8B-Instruct \
  --dtype bfloat16 \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.90 \
  --port 8000
```

**第 2 步：先跑 2 道题快速冒烟（约 1 分钟确认连通）**
```bash
python -m ccfa_baselines.run_6methods \
  --provider vllm \
  --base-url http://127.0.0.1:8000/v1 \
  --model meta-llama/Llama-3.1-8B-Instruct \
  --methods native_no_rag v3_fusion \
  --benchmarks industryor_pure_81 \
  --cases industryor_11 industryor_12 \
  --workers 2 \
  --solver-limit 120 \
  --out-root outputs/smoke_llama31_8b
```

**第 3 步：正式评测 566 题净集 + `Lit-Hard-100`（`原生无 RAG` vs `R3-Fusion`，求解上限 1h）**
```bash
python -m ccfa_baselines.run_6methods \
  --provider vllm \
  --base-url http://127.0.0.1:8000/v1 \
  --model meta-llama/Llama-3.1-8B-Instruct \
  --methods native_no_rag v3_fusion \
  --suite clean666 \
  --efforts disabled \
  --workers 16 \
  --solver-limit 3600 \
  --out-root outputs/llama31_8b_clean666
```
> 若同事机器上装有 `gurobipy` 许可证并希望把 6 个方法全部跑满，只需将 `--methods native_no_rag v3_fusion` 改为 `--methods all6`。

---

### 场景 2：测试 `ORLM-LLaMA-3-8B`（运筹垂域全参微调开源模型）

**模型下载链接**（完全公开免门禁 `gated: False`）：
- Hugging Face 官方仓库：https://huggingface.co/CardinalOperations/ORLM-LLaMA-3-8B
- 国内免代理镜像直连：https://hf-mirror.com/CardinalOperations/ORLM-LLaMA-3-8B

**第 1 步：安装 `coptpy` 并启动 `vLLM` 服务**（`ORLM` 基于 `LLaMA-3-8B`，最大上下文长度为 `8192`）
```bash
pip install coptpy

vllm serve /path/to/ORLM-LLaMA-3-8B \
  --served-model-name CardinalOperations/ORLM-LLaMA-3-8B \
  --dtype bfloat16 \
  --max-model-len 8192 \
  --gpu-memory-utilization 0.90 \
  --port 8001
```

**第 2 步：按 `ORLM` 官方 `coptpy` 微调提示词模板评测 566 题净集 + `Lit-Hard-100`**
```bash
python -m ccfa_baselines.run_6methods \
  --provider vllm \
  --base-url http://127.0.0.1:8001/v1 \
  --model CardinalOperations/ORLM-LLaMA-3-8B \
  --methods orlm_copt \
  --suite clean666 \
  --efforts disabled \
  --workers 16 \
  --solver-limit 3600 \
  --out-root outputs/orlm_llama3_8b_clean666
```

---

### 场景 3：测试 `Qwen3` 系列模型（如 `Qwen3-4B` / `Qwen3-8B` / `Qwen3-14B`，同时跑 `Disabled` 与 `Low` 双思考档）

```bash
vllm serve /path/to/Qwen3-14B \
  --served-model-name Qwen/Qwen3-14B \
  --dtype bfloat16 \
  --max-model-len 36864 \
  --gpu-memory-utilization 0.90 \
  --port 8002

# --efforts disabled low 会自动通过 chat_template_kwargs 分别测试关闭思考链与开启思考链
python -m ccfa_baselines.run_6methods \
  --provider vllm \
  --base-url http://127.0.0.1:8002/v1 \
  --model Qwen/Qwen3-14B \
  --methods native_no_rag v3_fusion \
  --suite clean666 \
  --efforts disabled low \
  --workers 16 \
  --solver-limit 3600 \
  --out-root outputs/qwen3_14b_clean666
```

---

## 五、输出结果文件说明与断点续跑

1. **自动断点续跑**：每个 `方法 / 思考档位 / 数据集` 子目录跑完后会原子写入 `scores.csv` 和 `summary.json`（含 `complete: true`）。中途中断后用相同 `--out-root` 重跑会自动跳过已完成的数据集单元。
2. **结果汇总表**：全部完成后，`--out-root` 根目录下会自动生成 **`overall_summary.csv`**，汇总每个方法在各数据集上的总题数 `n`、正确题数 `correct`、准确率 `accuracy_pct`、调用次数与耗时，直接发回 `overall_summary.csv` 和各子目录下的 `scores.csv` / `summary.json` 即可合并进论文总表。
