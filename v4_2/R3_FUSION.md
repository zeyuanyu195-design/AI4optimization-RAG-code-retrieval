# MIPLIB-NL 上的 R3 对照与融合实验

[主入口](r3_fusion.py)负责生成、盲审、选解与判分。[orig_r3.py](orig_r3.py) 复用同一入口并关闭前置增强。[R3-Plus](R3_PLUS.md) 也保留原始整案，和 Fusion 共用局部参考选择、补全、求解与仲裁代码。历史 High 的 92/194 仅用于追溯，当前配置的效果应与同条件 A 组逐题比较。

## 三组的差异

| 组别 | NS 的生成提示 | R2 的生成与合成提示 | 含义 |
|---|---|---|---|
| A 原版流程对照 | 原整案 | 原整案与易错点 | 不运行任务拆分、局部检索与五要素补全 |
| B 对称增强 | 原整案加增强内容 | 原整案、易错点加增强内容 | 默认，两路共享本题的一份增强计划 |
| C 互补增强 | 原整案加增强内容 | 与 A 组的 R2 相同 | 保留一条不使用新计划的分支，最终仍由仲裁选解 |

```mermaid
flowchart TD
    A["公开题面 + BGE-M3/BM25 原始混合检索池"] --> B["锁定整案参考 (Top 1-4: 题面 + 数学模型 + Python代码 + R2易错点)"]
    B --> C{"是否开启前置增强"}
    C -->|"关闭 (A 原版 R3)"| F["NS / R2 两路使用原版整案提示"]
    C -->|"开启 (--preset v3)"| D["整案结构与易错点脱敏引导的 3+k 分步拆分 (anchor_split)"]
    D --> E["机制级覆盖门控 (targeted: 89.6% 子任务由整案覆盖, 仅未覆盖机制补最多3条局部片段)"]
    E --> G["求解前规则推导 + 按需门控五要素补全 (生成 TARGET PLAN)"]
    G --> H["互补双分支构建: NS=原整案+局部补缺+TARGET PLAN | R2=纯原版整案+易错点"]
    H --> I["双分支独立生成代码 + HiGHS 求解 + 构建恢复 + 反例语义审计"]
    F --> I
    I --> I2{"NS 初解是否为 infeasible 且开启 --completion feedback?"}
    I2 -->|"是 (可选显式开启 --completion feedback)"| I3["盲态五要素复核 + 代码修复 -> 仅当 HiGHS 最优且反例审计 0 反例时采纳"]
    I2 -->|"否 (--preset v3 默认 gated)"| J
    I3 --> J["盲审对比仲裁 (selection=fusion: 注入易错点 + 负值/分数解检测 + optimal vs infeasible 跨状态全量CSV核验)"]
    J --> K["选解冻结 (frozen.json) -> 读取 test_set.json 统一判分"]
    K -.-> L["独立离线错误归因与补丁验证 (r3_diagnose.py, 不回写成绩)"]
```

## 运行可比较的 A、B、C

在项目根目录使用 PowerShell。以下命令调用付费模型。示例使用华为 MaaS 的 Low 档，40 个题目并发，构建上限 60 秒。每次 HiGHS 求解独立限时 3600 秒。**单题累计可能超过一小时**，包括两路、修复和可选的合成。若要把整题求解累计时间限制在一小时，三组一律改用 `--budget shared`。生成、审计、构建耗时另计。`per_candidate` 让每条分支的初解与修复共享 3600 秒，合成另计。

```powershell
$root = "analysis/v4_2/miplib194/fusion_v2/low"
$common = @("--provider","maas","--key-file",".\maas_key.txt","--effort","low","--workers","40","--budget","per_solve","--solver-limit","3600")
python -m v4_2.orig_r3 @common --out "$root/A"
if ($LASTEXITCODE -ne 0) { throw "A 组未完成" }
# 最新定稿完整融合方案 (--preset v3 等价于 --planning anchor_split --local-rag targeted --completion gated --branch-mode complementary --selection fusion；如需额外启用初解不可行后的盲态五要素反馈修复，显式追加 --completion feedback)
python -m v4_2.r3_fusion @common --out "$root/V3_fusion" --rerank-cache "$root/A" --preset v3
if ($LASTEXITCODE -ne 0) { throw "融合组未完成" }
```

- A 等同于 Fusion 的 `--planning off --local-rag off --completion off`。默认在原版 BGE-M3 与 BM25 的混合排名中选取 5 至 20 个候选，用当前模型重排。不会根据新拆分再次计算稠密向量。
- B、C 复用 A 的整案选择。程序在调用模型前核验配置、模型、语料、公开输入和每题冻结的重排摘要。缓存缺失或冲突会停止，不会重新选例。旧版实验另存，切换版本请使用新目录。
- 复核历史 High 整案时，三组都用 `--anchors frozen`，去掉两处 `--rerank-cache`。冻结选例不会自动切换当前模型和思考档位。
- 比较程序只读已完成的三组成绩，检查题集、模型、预算、整案和 C 组的 R2 输入，列出每组正确数以及逐题救回、退化与净变化。B、C 使用独立的模型采样，计划可能不同。`different_ns_prompts_B_C` 列出 NS 输入不同的题，此时两组差异不能完全归因于 R2 是否增强。

## 实现与边界

1. [整案加载](r3_anchors.py)保留已选案例的题面、数学模型与完整 Python 代码，R2 保留易错点。整案预算 12,288 BGE token，局部片段另计 1,800。增强内容追加到原始用户消息末尾。
2. [分步建模](r3_split.py)在求解前完成清单、符号声明、目标函数与各类约束（`3+k` 次调用）；`--planning anchor_split` 通过 `sanitize_anchor_hint` 将 Top-1 整案参考脱敏后的结构骨架与 `modeling_pitfalls` 注入每一步规划。[覆盖判断](r3_coverage.py)在 `--local-rag targeted` 下采用 `mechanism_coverage` 机制级门控，整案已覆盖子任务直接跳过局部检索，仅在缺失特殊线性化机制或无整案命中时由[参考选择](r3_front.py)补充至多 3 条高置信局部片段。
3. [补全](planner.py)在 `--preset v3` 默认的 `--completion gated` 下先对明确有界的指示约束或特殊极值目标作规则推导与求解前按需门控补全（含 `fixed_cost_missing` 与 `fixed_cost_question` 等结构警报）；若显式传入 `--completion feedback`，当主路初解返回 `infeasible` 时还会额外调用 `complete_plan_from_solver_feedback` 执行盲态五要素复核与代码修复，且修复解必须通过反例审计（0 反例）才被采纳。
4. [求解与修复](r3_branches.py)在初次构建失败后尝试一次常规修复。R2 如仍构建失败，有两次紧凑建模恢复机会。语义修订引发构建错误时，NS 和 R2 各有一次独立的语法修复。R2 复查问题数和解向量规模，修订无效时保留原有效解。
5. [盲审仲裁](r3_pair.py)在 `--selection fusion` 下显式注入公共检索案例的 `modeling_pitfalls` 以及负变量/分数变量统计，对 `optimal vs optimal` 目标冲突和 `optimal vs infeasible` 混合状态统一运行全量 CSV 与约束校验（3 次脚本自愈）。两路均无有效结论时保留 R2，全程零真值暴露。
6. 选择冻结后才读取参考答案。`scores.csv` 中的初解成绩包含常规构建修复，额外恢复与语义修订另计。`summary.json` 中的 `gained_over_r2` 只比较本组仲裁结果与本组 R2。跨组请用 [r3_compare.py](r3_compare.py)。[错误归因](r3_diagnose.py)是独立的评测后步骤，验证结果不回写原始成绩。

## 其他消融与离线验证

| 对照目的 | 相对 B 的参数调整 |
|---|---|
| 一次提取五要素 | `--planning joint` |
| 关闭局部补充 | `--local-rag off` |
| 只保留确定性规则 | `--completion rules` |
| 关闭规则和模型补全 | `--completion off` |
| 关闭整案，仅保留局部 | `--whole-rag off --local-rag only`，移除重排缓存，仍使用 gated |

```powershell
python -B -m unittest discover -s v4_2/tests
python -B -m unittest v3_neuro_symbolic.test_blind_inputs
```

[融合回归测试](tests/test_r3_fusion.py)将冻结对照的两路首轮提示与 194 题历史归档逐字比较。小规模端到端验证使用固定模型回复和本地求解器，不代表在线准确率。

评测完成后可独立运行错题诊断，以下示例会调用模型。

```powershell
python -m v4_2.r3_diagnose --run-dir "$root/B" --out "$root/diagnosis_B" --online --provider maas --key-file .\maas_key.txt --effort low --trials 3
```
