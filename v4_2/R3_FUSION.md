# R3-Fusion (`v4_2`) 架构机制与消融参数说明

[主入口](r3_fusion.py)负责三层九模块检索增强建模、盲审仲裁、哈希冻结与统一判分；[no_rag.py](no_rag.py) 与 [v3_rag.py](v3_rag.py) 分别提供纯净单轮无检索基线与第一层基础五要素整案检索基线；[orig_r3.py](orig_r3.py) 提供关闭第二层前置规划的原版双路对照。完整安装与多基准命令行教程见仓库根目录 [USAGE.md](../USAGE.md)。

## 一、三层九模块与三种双分支配置

| 组别 | 左路 `NS` 的生成提示 | 右路 `R2` 的生成与合成提示 | 对应配置含义 |
|---|---|---|---|
| 原版双路对照（`orig_r3`） | 原整案 | 原整案 + 易错点 | 不运行第二层任务拆分、局部检索与五要素补全 |
| 早期对称增强（无参默认） | 原整案 + 增强计划 | 原整案 + 易错点 + 增强计划 | 两路共享同一份增强计划，未隔离规划扰动 |
| **定稿互补融合（`--preset v3`）** | 原整案 + 按需局部补缺 + `TARGET PLAN` | 纯原版整案 + 易错点 | 左路深度结构化建模、右路稳健整案保底，经融合盲审仲裁选解 |

```mermaid
flowchart TD
    A["公开题面 + BGE-M3/BM25 原始混合检索池"] --> B["L1 (M1+M2): 锁定整案参考 (Top 1-4: 题面 + 数学模型 + Python代码 + 易错护栏)"]
    B --> C{"是否开启 --preset v3"}
    C -->|"关闭 (orig_r3)"| F["NS / R2 两路使用原版整案提示"]
    C -->|"开启 (--preset v3)"| D["M4 + M3: Top-1 整案数值脱敏骨架引导的 3+k 分步拆分 (anchor_split)"]
    D --> E["M5: 机制缺口覆盖门控 (targeted: 仅对整案未覆盖机制按需补 <=3 条局部片段)"]
    E --> G["M6: 确定性规则推导 + 2 轮一致性门控五要素补全 (gated -> TARGET PLAN)"]
    G --> H["M8 互补双路分工: NS=原整案+局部补缺+TARGET PLAN | R2=纯原版整案+易错点"]
    H --> I["M7 单路验证修复: 双分支独立生成代码 + HiGHS 求解 + 构建恢复 + 反例语义审计"]
    F --> I
    I --> J["M9 融合盲审仲裁 (selection=fusion: 注入易错点 + 负值/分数解检测 + 全量 CSV 核验)"]
    J --> K["选解哈希冻结 (frozen.json) -> 读取 test_set.json 统一判分"]
    K -.-> L["独立离线错误归因与补丁验证 (r3_diagnose.py, 不回写成绩)"]
```

## 二、标准运行示例（云端 API 与本地 `vLLM`）

在仓库根目录执行（先通过环境变量设置 `MAAS_API_KEY`、`DEEPSEEK_API_KEY`，或连接本地 `--provider vllm`）：

```bash
export MAAS_API_KEY="your_api_key_here"

# 1. 纯净无 RAG 单轮基线（统计 summary.json -> init_correct）
python -m v4_2.no_rag --provider maas --benchmark industryor_pure_81 --effort low --workers 40 --solver-limit 3600 --out outputs/ind_low/no_rag

# 2. 纯净基础五要素 RAG 单轮基线（Only-L1，统计 summary.json -> init_correct）
python -m v4_2.v3_rag --provider maas --benchmark industryor_pure_81 --effort low --workers 40 --solver-limit 3600 --out outputs/ind_low/v3_rag

# 3. 最新定稿完整方案 R3-Fusion（必须显式传 --preset v3，统计 summary.json -> correct）
# --preset v3 等价于: --whole-rag on --planning anchor_split --local-rag targeted --completion gated --rounds 2 --branch-mode complementary --selection fusion --verify
python -m v4_2.r3_fusion --preset v3 --provider maas --benchmark industryor_pure_81 --effort low --workers 40 --solver-limit 3600 --out outputs/ind_low/v3_fusion

# 4. 本地 vLLM 部署开源模型（如 Qwen/Qwen3-8B）
python -m v4_2.r3_fusion --preset v3 --provider vllm --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-8B --benchmark optibench_sep --effort low --workers 32 --solver-limit 3600 --out outputs/qwen3_low/optibench_sep
```

## 三、3 层 9 模块单拆消融参数对照

| 消融目标 | CLI 参数组合 |
|---|---|
| `Full − M1`（拿掉案例库） | `--whole-rag off --planning split --local-rag off --completion gated --branch-mode complementary --selection fusion` |
| `Full − M2`（拿掉第一层整案检索） | `--whole-rag off --planning split --local-rag only --completion gated --branch-mode complementary --selection fusion` |
| `Full − M4`（拿掉脱敏案例引导） | `--preset v3 --planning split` |
| `Full − M3`（拿掉 `3+k` 分步规划） | `--preset v3 --planning joint` |
| `Full − M5`（拿掉局部子任务检索） | `--preset v3 --local-rag off` |
| `Full − M6`（拿掉 2 轮门控计划补全） | `--preset v3 --completion off` |
| `Full − M8`（退化为单路） | 读取 `--preset v3` 输出 `summary.json` 中的 `ns_correct` |
| `Full − M7`（拿掉单路神经符号验证） | `--preset v3 --no-verify` |
| `Full − M9`（拿掉双路盲审仲裁选择） | `--preset v3 --selection no_arbitration` |

## 四、单元测试与离线错误归因

```bash
python -B -m unittest discover -s v4_2/tests
python -B -m unittest v3_neuro_symbolic.test_blind_inputs

# 评测冻结后独立错题归因（不回写原始成绩）
python -m v4_2.r3_diagnose --run-dir outputs/ind_low/v3_fusion --out outputs/ind_low/diagnosis --online --provider maas --effort low --trials 3
```
