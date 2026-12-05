Sets
- I: candidate players in target_games.csv also present in results_target_advanced.csv (matched on Player)
- P: distinct court positions appearing among i ∈ I (target_games.csv: Pos), with I_j = {i ∈ I : Pos_i = j} for each j ∈ P

Parameters
- p_i: predicted fantasy points of player i ∈ I (results_target_advanced.csv: PredictedFantasyPoints)
- s_i: contest salary of player i ∈ I (target_games.csv: Salary)
- S: total lineup salary cap (parameters.csv: salary_cap)

Variables
- y_i ∈ {0, 1}: 1 if player i is selected for the lineup, ∀ i ∈ I

Objective
- max Σ_{i∈I} p_i · y_i

Constraints
- Position requirement: Σ_{i∈I_j} y_i = 1, ∀ j ∈ P
- Salary cap: Σ_{i∈I} s_i · y_i ≤ S
