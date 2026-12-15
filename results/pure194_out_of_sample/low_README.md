# 新建纯净基准（IndustryOR-81 + MAMO ComplexLP-113 = 194 题）Low 档评测报告

## 一、实验设置

- **评测基准**：基于 `availability_1568.csv` 筛选出的 `release_1568_20261212_v1` 纯净可用子集（剔除 `暂不使用` 与需外部修复版金标的 `final_recovery_393` 题目），与 305 例 `corpus_v3.jsonl` 参考库 **0% 重叠**，且**全程未参与任何提示词调参（100% 样本外泛化测试）**：
  - `IndustryOR` 纯净子集：**`81` 题**
  - `MAMO ComplexLP` 纯净子集：**`113` 题**
  - 合计：**`194` 题**
- **模型与推理档位**：华为云 MaaS `deepseek-v4.1-flash-1017`，`reasoning_effort = "low"`。
- **并发与求解上限**：4 台 40 核 CPU 服务器，每台 40 并发，`--solver-limit 3600 --build-limit 60 --budget per_solve`。
- **对比组别**：
  1. **无 RAG 基线（`v4_2.no_rag`）**：无检索参考，1 次盲态生成 + 至多 1 次构建报错修复。
  2. **完整新方案（`v4_2.r3_fusion --preset v3`）**：`planning=anchor_split`（整案脱敏骨架与易错点引导的 `3+k` 分步规划）+ `local_rag=targeted`（机制级覆盖门控，仅在 `38 / 194 = 19.6%` 题目上补充高置信局部片段）+ `completion=gated`（确定性规则推导 + 门控五要素补全）+ `branch_mode=complementary`（`NS` 融合增强分支 + `R2` 纯原版整案与易错点分支）+ `selection=fusion`（注入公共易错点与连续/整数变量类型标注的盲审对比仲裁）。
- **盲测与哈希完整性**：全部 `2 × 194 = 388` 个题目目录均在零接触 `test_set.json` 条件下生成并写入 `frozen.json` SHA-256 校验，本地合并后已通过离线哈希完整性复验。

---

## 二、核心结果总表

| 数据集 | 题数 | 无 RAG 基线 (`no_rag`) | 新方案 `NS` 单路 | 新方案 `R2` 单路 | 完整新方案最终选解 (`v3_fusion`) | 相对无 RAG 净增益 | 相对单路 `R2` 净增益 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`IndustryOR` 纯净集** | `81` | `66 / 81` (`81.48%`) | `69 / 81` (`85.19%`) | `72 / 81` (`88.89%`) | **`74 / 81` (`91.36%`)** | **`+8` (`+9.88%`)** | **`+2`** (`+3 / -1`) |
| **`MAMO ComplexLP` 纯净集** | `113` | `92 / 113` (`81.42%`) | `94 / 113` (`83.19%`) | `94 / 113` (`83.19%`) | **`96 / 113` (`84.96%`)** | **`+4` (`+3.54%`)** | **`+2`** (`+4 / -2`) |
| **合计（样本外 194 题）** | **`194`** | **`158 / 194` (`81.44%`)** | **`163 / 194` (`84.02%`)** | **`166 / 194` (`85.57%`)** | **`170 / 194` (`87.63%`)** | **`+12` (`+6.19%`)** | **`+4`** (`+7 / -3`) |

---

## 三、关键观察

1. **相对无 RAG 显著净增 `+12` 题，且负向退化极少（13 救回 vs 1 退化）**：
   - 在 `IndustryOR`（81 题）上，无 RAG 答对 `66` 题，完整新方案答对 **`74` 题（`91.36%`）**，救回 `8` 道错题（`industryor_20, 24, 46, 55, 61, 95, 96, 98`），**`0` 道退化**（双侧符号检验 $p = 0.0078$）。
   - 在 `MAMO ComplexLP`（113 题）上，无 RAG 答对 `92` 题，完整新方案答对 **`96` 题（`84.96%`）**，救回 `5` 道错题（`mamo_complexlp_10, 50, 58, 122, 194`），仅退化 `1` 道（`mamo_complexlp_210`）。
   - 合并 194 题共消除无 RAG 错题 `36` 道中的 `12` 道（错题消除率 **`33.3%`**，双侧精确符号检验 `13 vs 1` 的 $p = 0.0018$）。
2. **互补双分支与脱敏后的 `fusion` 盲审仲裁在样本外表现稳健**：
   - 全场 194 题中两路一致（`agreement`）共 `178` 题，进入 `fusion` 盲审仲裁的分歧题共 `16` 题，**`0` 次 `pair_error` 脚本故障**。
   - 在双分支并集上限 `172 / 194` 中，最终选解拿到 **`170 / 194`（并集捕获率 `98.8%`）**，在两套数据集上均比同轮单路纯 `R2` 稳定高出 `+2` 题（合计较单路 `R2` 净增 `+4` 题：救回 `7` 题、仅误翻 `3` 题）。
3. **机制级覆盖门控有效抑制了局部检索噪声**：
   - `targeted` 门控仅在 `38 / 194`（`19.6%`）题上按需补充局部片段（`IndustryOR` `17 / 81`、`MAMO` `21 / 113`），避免了全量塞入局部片段对连续/整数变量域的干扰。

## 四、结果归档路径

- 汇总对比 JSON：[comparison_summary.json](comparison_summary.json)
- `IndustryOR-81` 无 RAG：[industryor_pure_81/no_rag/summary.json](industryor_pure_81/no_rag/summary.json) · [scores.csv](industryor_pure_81/no_rag/scores.csv)
- `IndustryOR-81` 完整新方案：[industryor_pure_81/v3_fusion/summary.json](industryor_pure_81/v3_fusion/summary.json) · [scores.csv](industryor_pure_81/v3_fusion/scores.csv)
- `MAMO-113` 无 RAG：[mamo_complexlp_pure_113/no_rag/summary.json](mamo_complexlp_pure_113/no_rag/summary.json) · [scores.csv](mamo_complexlp_pure_113/no_rag/scores.csv)
- `MAMO-113` 完整新方案：[mamo_complexlp_pure_113/v3_fusion/summary.json](mamo_complexlp_pure_113/v3_fusion/summary.json) · [scores.csv](mamo_complexlp_pure_113/v3_fusion/scores.csv)
