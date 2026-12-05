Sets
- T: planning years, ordered (data/requirements.csv: year); t−1 is the previous year
- S: skill categories with rank r_s (data/skills.csv: skill, rank); u, m, k denote ranks 1 (unskilled), 2 (semi-skilled), 3 (skilled)

Parameters
- w0_s: current workforce (skills.csv: current_workforce)
- a_s: first-year attrition of recruits (skills.csv: rookie_attrition)
- b_s: attrition of experienced workers (skills.csv: veteran_attrition)
- d_ts: workforce requirement (requirements.csv: demand)
- H_ts: recruitment limit (requirements.csv: max_hiring)
- δ: attrition of downgraded workers; O: max total overmanning per year; P: max part-time per skill; ρ: part-time productivity; U: max unskilled→semi-skilled trainees; θ: max semi-skilled→skilled trainees as fraction of the skilled workforce (parameters.csv)

Variables (all continuous)
- 0 ≤ h_ts ≤ H_ts: recruits; 0 ≤ p_ts ≤ P: part-time workers
- w_ts ≥ 0: available workforce; l_ts ≥ 0: layoffs; e_ts ≥ 0: overmanning
- x_tss' ≥ 0: workers moved from skill s to skill s' (s ≠ s')

Objective
- min Σ_{t∈T} Σ_{s∈S} l_ts

Constraints
- Balance: w_ts = (1−b_s)·w_{t−1,s} + (1−a_s)·h_ts + Σ_{s': r_s' < r_s} [(1−b_s)·x_ts's − x_tss'] + Σ_{s': r_s' > r_s} [(1−δ)·x_ts's − x_tss'] − l_ts, ∀ t ∈ T, s ∈ S, with w_{0,s} = w0_s
- Requirement: w_ts = d_ts + e_ts + ρ·p_ts, ∀ t ∈ T, s ∈ S
- Unskilled training: x_tum ≤ U, ∀ t ∈ T
- No direct upgrade: x_tuk = 0, ∀ t ∈ T
- Semi-skilled training: x_tmk ≤ θ·w_tk, ∀ t ∈ T
- Overmanning: Σ_{s∈S} e_ts ≤ O, ∀ t ∈ T
