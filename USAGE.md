# R3-Fusion (`v4_2`) 完整安装、复现与消融实验使用手册

本文档提供本仓库从零克隆到运行 **无 RAG 基线**、**基础五要素 RAG**、**完整版 `R3-Fusion`（`--preset v3`）** 以及 **3 层 9 模块全量消融实验** 的完整命令行说明，同时支持云端 API（华为云 ModelArts MaaS / DeepSeek 官方 API）与本地 `vLLM` / OpenAI 兼容服务（如开源 `Qwen/Qwen3-8B`、`meta-llama/Llama-3.1-8B-Instruct`、`CardinalOperations/ORLM-LLaMA-3-8B`）。

> **多模型 × 六方法统一对比测试快捷入口**：如需在新开源模型上一键运行 **公平原生 Python 无 RAG（`native_no_rag`）**、**`ORLM` 垂域微调（`orlm_copt`）**、**`OptiTree`**、**`ReLoop`**、**`SAC-Opt`**、**`AutoFormulator`** 与 **`R3-Fusion`**（含 566 题净集 `--suite clean566` 及新增高难集 `lit_hard_100`），请直接参阅 **[ccfa_baselines/README.md](ccfa_baselines/README.md)**。

---

## 一、环境准备与一键基准校验

### 1. 系统与依赖安装
建议使用 **Python 3.10–3.14**（Linux / macOS / Windows 均支持；底层 LP/MILP 求解器直接调用 `scipy.optimize.milp` 内置的 `HiGHS`，无需安装商业求解器或申请许可证）：

```bash
git clone https://github.com/zeyuanyu195-design/AI4optimization-RAG-code-retrieval.git
cd AI4optimization-RAG-code-retrieval

pip install -r requirements.txt
```

`requirements.txt` 仅包含三个轻量核心依赖：
- `numpy>=1.26`
- `scipy>=1.11`（提供隔离进程内的 `HiGHS` 混合整数线性规划求解器）
- `tokenizers>=0.15`（用于加载 `BGE-M3` 分词器执行精确检索预算计量）

### 2. 一键初始化与 776 题完整性校验
首次克隆仓库后，运行预检脚本自动解压 `MIPLIB-NL` 的 1,088 个外置 CSV/JSON 数据表（`v3_miplib_high/miplib_public_194.tar.xz`），将共享检索库文件（`corpus.jsonl`、`documents.json`、`tokenizer.json`）分发至各基准工作区，并对全部 7 大基准（共 776 题）及外置表执行校验：

```bash
python scripts/setup_benchmarks.py
```

看到 `ALL READY: 776 problems across 7 benchmarks` 即表示全部数据、外置表与隔离沙盒求解器已就绪（注：即使未手动执行该脚本，直接调用 `v4_2.no_rag`、`v4_2.v3_rag` 或 `v4_2.r3_fusion` 时也会在启动阶段自动触发同等初始化）。

---

## 二、内置 7 大评测基准（共 776 题）参数一览

通过 `--benchmark <键名>` 选择评测集（逐题开源上游 ID、原始链接与金标真值见 [`data/benchmarks_7sets_index.csv`](data/benchmarks_7sets_index.csv)）：

| `--benchmark` 参数值 | 数据集名称 | 题目数 | 外置 CSV/JSON 数据表 | 与 305 例检索库样本重叠 | 典型单题求解特征 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `miplib` | `MIPLIB-NL` | `194` | 含 1,088 个外置表 | 18 题同族（176 题跨族 0% 重叠） | 工业级大规模 MILP，建议 `--solver-limit 3600` |
| `optmath` | `OptMath-Bench` | `194` | 纯内联文本 | `0%` | 复杂组合与非线性线性化建模 |
| `mamo_complexlp_pure_113` | `MAMO ComplexLP`（纯净集） | `113` | 纯内联文本 | `0%` | 多约束耦合线性/整数规划，秒级求解 |
| `industryor_pure_81` | `IndustryOR`（纯净集） | `81` | 纯内联文本 | `0%` | 真实工业运营优化问题，秒级求解 |
| `optibench_sep` | `OptiBench-Sep` | `77` | 含外置表 | `0%` | 题面叙述与外部 CSV 数据分离场景 |
| `logior` | `LogiOR` | `76` | 纯内联文本 | `0%` | 物流与供应链运筹建模 |
| `orbench` | `OR-Bench` | `41` | 含超宽外置表 | `0%` | 大规模企业多表联合建模 |
| `lit_hard_100` | `Lit-Hard-100` | `100` | 内联文本与结构化 JSON | `0%` | 复杂多阶段调度、随机规划与组合优化高难题集 |

---

## 三、复现必读：两项关键规范

1. **运行完整版 `R3-Fusion` 必须显式加上 `--preset v3`**：
   - `v4_2.r3_fusion` 的无参默认值保留了早期对称对照配置（`planning="split"`, `local_rag="supplement"`, `branch_mode="symmetric"`, `selection="original"`）。
   - 显式传入 **`--preset v3`** 才会启用完整定稿架构（等价于 `--whole-rag on --planning anchor_split --local-rag targeted --completion gated --rounds 2 --branch-mode complementary --selection fusion --verify`）。漏传 `--preset v3` 会导致准确率显著偏低。
2. **纯净单轮直出基线统计口径**：
   - **`1. 无 RAG`**（`v4_2.no_rag`）与 **`2. 基础五要素 RAG`**（`v4_2.v3_rag`）均作为**纯净单轮生成基线**，统一统计首轮直出正确题数（即输出目录 `summary.json` 中的 **`init_correct`** 字段，或 `scores.csv` 中的 **`init_correct`** 列）。
   - 一切沙盒构建修复、神经符号反例验证与互补双分支盲审仲裁均属于 **`R3-Fusion`** 架构机制，完整方案统计 `summary.json` 中的 **`correct`** 字段（或 `scores.csv` 中的 **`selected_correct`** 列）。

---

## 四、模型服务接入方式（云端 API 与本地 `vLLM`）

所有运行器（`v4_2.no_rag`、`v4_2.v3_rag`、`v4_2.r3_fusion`、`v4_2.orig_r3`）共享统一的模型接入参数：

### 方式 A：华为云 ModelArts MaaS（默认 `--provider maas`）
```bash
export MAAS_API_KEY="your_maas_api_key"
# Windows PowerShell: $env:MAAS_API_KEY = "your_maas_api_key"
# 默认模型为 deepseek-v4.1-flash-1017，也可通过 --model 指定其他模型名称
```

### 方式 B：DeepSeek 官方 API（`--provider deepseek`）
```bash
export DEEPSEEK_API_KEY="your_deepseek_api_key"
# 默认模型为 deepseek-flash，可通过 --model 覆盖
```

### 方式 C：本地 `vLLM` 部署开源模型（如 `Qwen/Qwen3-8B`，`--provider vllm`）
先在本地或 GPU 服务器启动 OpenAI 兼容 `vLLM` 服务：
```bash
vllm serve Qwen/Qwen3-8B \
  --dtype bfloat16 \
  --max-model-len 36864 \
  --gpu-memory-utilization 0.90 \
  --port 8000
```
随后在评测命令中传入 `--provider vllm --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-8B`：
- 当 `--effort disabled` 时，客户端自动向 `vLLM` 发送 `chat_template_kwargs={"enable_thinking": false}` 并严格校验 `reasoning_tokens == 0`；
- 当 `--effort low` 时，自动发送 `chat_template_kwargs={"enable_thinking": true}` 开启思考链。
- 如需接入其他标准 OpenAI 兼容网关，可使用 `--provider openai --base-url https://your-endpoint/v1` 并设置 `OPENAI_API_KEY`。

---

## 五、三组主实验标准运行命令

### 1. 快速单题冒烟验证（约 1 分钟确认全链路连通）
在正式跑全量基准前，建议先用 `--cases` 指定 1–2 道快速题目测试 API 与沙盒环境：

```bash
export MAAS_API_KEY="your_maas_api_key"

python -m v4_2.r3_fusion --preset v3 \
  --benchmark industryor_pure_81 \
  --cases industryor_11 industryor_12 \
  --effort low \
  --workers 2 \
  --solver-limit 120 \
  --out outputs/smoke_test/v3_fusion
```

### 2. 云端模型（`DeepSeek V4.1 Flash`）全量基准三组对比
以样本外纯净集 `industryor_pure_81`（81 题）为例（`--effort low` 为低思考强度，改为 `--effort disabled` 即测试关闭思考链）：

```bash
export MAAS_API_KEY="your_maas_api_key"

# 1) 无 RAG 基线（读取 summary.json 中的 init_correct）
python -m v4_2.no_rag \
  --provider maas \
  --benchmark industryor_pure_81 \
  --effort low \
  --workers 40 \
  --solver-limit 3600 \
  --out outputs/industryor_low/no_rag

# 2) 基础五要素 RAG 基线（Only-L1，读取 summary.json 中的 init_correct）
python -m v4_2.v3_rag \
  --provider maas \
  --benchmark industryor_pure_81 \
  --effort low \
  --workers 40 \
  --solver-limit 3600 \
  --out outputs/industryor_low/v3_rag

# 3) 完整新方案 R3-Fusion（必须携带 --preset v3，读取 summary.json 中的 correct）
python -m v4_2.r3_fusion --preset v3 \
  --provider maas \
  --benchmark industryor_pure_81 \
  --effort low \
  --workers 40 \
  --solver-limit 3600 \
  --out outputs/industryor_low/v3_fusion
```

### 3. 本地开源小模型（`Qwen/Qwen3-8B` via `vLLM`）运行命令
对开源小模型推荐显式加上 `--sandbox relaxed`（或设置环境变量 `AI4OPT_RELAXED_SANDBOX=1`），在保持进程隔离与输入 SHA-256 校验的同时放宽非安全 Python 语法限制，并启用小模型双路仲裁双向证据一致性校验（沙盒模式会自动记录进 `configuration.json` 防止新旧配置同目录混跑）：
```bash
# 关闭思考链 (Disabled)
python -m v4_2.r3_fusion --preset v3 \
  --sandbox relaxed \
  --provider vllm \
  --base-url http://127.0.0.1:8000/v1 \
  --model Qwen/Qwen3-8B \
  --benchmark optibench_sep \
  --effort disabled \
  --workers 32 \
  --solver-limit 3600 \
  --out outputs/qwen3_8b_disabled/optibench_sep/v3_fusion

# 开启低思考强度 (Low)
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

### 4. 整案重排缓存复用（`--rerank-cache`）与断点续跑
- **断点续跑**：所有运行器均以单题 `cases/<case_id>/frozen.json`（SHA-256 文件摘要）作为完成标记；若中途中断，使用**完全相同的参数与 `--out` 目录**重跑即可自动跳过已冻结题目并仅补跑未完成题目。
- **重排缓存复用**：在同一模型、同一 `--effort` 与同一基准上跑多组带 `whole_rag=on` 的实验时，可通过 `--rerank-cache <已完成组目录>` 直接复用经过 SHA-256 校验的 `reranked.json`，既省去重复重排开销，又保证各消融组整案参考 100% 对齐。

---

## 六、3 层 9 模块完整消融实验命令行参数速查表

在 271 题零超时样本外组合基准（`optibench_sep` 77 + `industryor_pure_81` 81 + `mamo_complexlp_pure_113` 113）上，全部 15 个层级与单模块消融组均可通过以下命令精确复现：

| 类别 | 消融实验组 | 运行入口与核心 CLI 参数 | 结果提取字段 |
| :--- | :--- | :--- | :--- |
| **基准锚点** | `0. 无 RAG 基线` | `python -m v4_2.no_rag ...` | `summary.json` → `init_correct` |
| **层级消融** | `Only-L1`（只保留第一层五要素整案检索） | `python -m v4_2.v3_rag ...` | `summary.json` → `init_correct` |
| **层级消融** | `Only-L2`（只保留第二层：带局部检索） | 同下方 `Full − M2` 运行目录 | `summary.json` → `ns_init_correct` |
| **层级消融** | `Only-L2*`（只保留第二层：纯无库版 `M3+M6`） | 同下方 `Full − M1` 运行目录 | `summary.json` → `ns_init_correct` |
| **层级叠加** | `L1 + L2`（保留前两层，去掉第三层） | 同下方 `Full` 运行目录 | `summary.json` → `ns_init_correct` |
| **第一层单拆** | `Full − M1`（拿掉案例库） | `python -m v4_2.r3_fusion --whole-rag off --planning split --local-rag off --completion gated --branch-mode complementary --selection fusion ...` | `summary.json` → `correct` |
| **第一层单拆** | `Full − M2`（拿掉第一层五要素整案检索） | `python -m v4_2.r3_fusion --whole-rag off --planning split --local-rag only --completion gated --branch-mode complementary --selection fusion ...` | `summary.json` → `correct` |
| **第二层单拆** | `Full − M4`（拿掉脱敏 Top-1 案例引导） | `python -m v4_2.r3_fusion --preset v3 --planning split ...` | `summary.json` → `correct` |
| **第二层单拆** | `Full − M3`（拿掉 `3+k` 分步规划，改联合提取） | `python -m v4_2.r3_fusion --preset v3 --planning joint ...` | `summary.json` → `correct` |
| **第二层单拆** | `Full − M5`（拿掉局部子任务检索） | `python -m v4_2.r3_fusion --preset v3 --local-rag off ...` | `summary.json` → `correct` |
| **第二层单拆** | `Full − M6`（拿掉 2 轮门控计划补全） | `python -m v4_2.r3_fusion --preset v3 --completion off ...` | `summary.json` → `correct` |
| **第三层单拆** | `Full − M8`（拿掉双路分工，退化为单路） | 同下方 `Full` 运行目录 | `summary.json` → `ns_correct` |
| **第三层单拆** | `Full − M7`（拿掉单路神经符号验证） | `python -m v4_2.r3_fusion --preset v3 --no-verify ...` | `summary.json` → `correct` |
| **第三层单拆** | `Full − M9`（拿掉双路盲审仲裁选择） | `python -m v4_2.r3_fusion --preset v3 --selection no_arbitration ...` | `summary.json` → `correct` |
| **完整方案** | **`Full`（`M1–M9` 三层九模块全开）** | `python -m v4_2.r3_fusion --preset v3 ...` | `summary.json` → `correct` |

---

## 七、输出目录结构、离线错因诊断与单元测试

### 1. 输出目录结构
每次评测运行在 `--out <目录>` 下生成如下标准化产物：
```text
<out_dir>/
├── configuration.json          # 运行参数、模型标识、公开输入与语料库 SHA-256 锁定清单
├── summary.json                # 整体完成标志 (complete: true) 与汇总准确率指标
├── scores.csv                  # 逐题评分明细（case_id, ns_init_correct, ns_correct, r2_correct, selected_correct 等）
└── cases/<case_id>/
    ├── reranked.json           # L1 混合检索与大模型重排选中的整案 ID
    ├── steps.json              # L2 3+k 分步提取轨迹与局部检索匹配记录
    ├── initial_plan.json       # 补全前的初始五要素结构化计划
    ├── plan.json               # M6 规则推导与 2 轮门控补全后的最终五要素计划
    ├── references.json         # 实际使用的整案与局部片段 Token 统计
    ├── NS/                     # 左路增强建模分支代码 (generation.py)、求解与反例验证结果 (result.json)
    ├── R2/                     # 右路原版整案+易错护栏分支代码与 CEGAR 验证结果
    ├── pair/decision.json      # M9 盲审对比仲裁脚本与裁决记录
    ├── selected/               # 最终锁定选解 (generation.py, public.json, result.json)
    └── frozen.json             # 判分前生成的全文件 SHA-256 冻结证书（保证判分严格后置、零真值泄漏）
```

### 2. 评测后独立离线错误归因（`v4_2.r3_diagnose`）
在评测全部冻结完成后，可对错题运行独立离线归因工具（仅输出诊断报告，绝不回写或修改原始评测成绩）：
```bash
export MAAS_API_KEY="your_maas_api_key"

python -m v4_2.r3_diagnose \
  --run-dir outputs/industryor_low/v3_fusion \
  --out outputs/industryor_low/diagnosis \
  --online \
  --provider maas \
  --effort low \
  --trials 3
```

### 3. 运行本地单元测试套件
无需联网或配置 API Key，即可在本地验证分步拆分、机制覆盖门控、盲审提示词防泄漏卫生、回退保护与 CLI 参数解析：
```bash
python -B -m unittest discover -s v4_2/tests
python -B -m unittest v3_neuro_symbolic.test_blind_inputs
```
