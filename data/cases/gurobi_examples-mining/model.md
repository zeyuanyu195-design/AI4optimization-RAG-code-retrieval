Sets
- T: ordered planning years (data/years.csv: year), starting at t_1 = 1
- M: mines (data/mines.csv: mine)

Parameters
- R_m: annual royalty in USD for keeping mine m open (mines.csv: royalties)
- K_m: annual extraction capacity of mine m in tons (mines.csv: capacity)
- q_m: ore quality grade of mine m (mines.csv: quality)
- Q_t: required blended ore quality grade in year t (years.csv: quality_target)
- N_max: maximum number of operating mines per year (parameters.csv: max_mines)
- p: selling price in USD per ton of blended ore (parameters.csv: selling_price)
- r: annual discount rate (parameters.csv: discount_rate)
- δ_t = (1 / (1 + r))^{t − 1}: present-value discount factor in year t

Variables
- blend_t ≥ 0, continuous: tons of blended ore produced and sold in year t, ∀ t ∈ T
- extract_{t,m} ≥ 0, continuous: tons of ore extracted from mine m in year t, ∀ t ∈ T, m ∈ M
- working_{t,m} ∈ {0, 1}: 1 if mine m actively operates in year t, 0 otherwise, ∀ t ∈ T, m ∈ M
- available_{t,m} ∈ {0, 1}: 1 if mine m is open (royalty-paying) in year t, 0 otherwise, ∀ t ∈ T, m ∈ M

Objective
- max Σ_{t∈T} p · δ_t · blend_t − Σ_{t∈T} Σ_{m∈M} R_m · δ_t · available_{t,m}

Constraints
- Operating mines limit: Σ_{m∈M} working_{t,m} ≤ N_max, ∀ t ∈ T
- Blended quality target: Σ_{m∈M} q_m · extract_{t,m} = Q_t · blend_t, ∀ t ∈ T
- Mass conservation: Σ_{m∈M} extract_{t,m} = blend_t, ∀ t ∈ T
- Extraction capacity: extract_{t,m} ≤ K_m · working_{t,m}, ∀ t ∈ T, m ∈ M
- Open to operate: working_{t,m} ≤ available_{t,m}, ∀ t ∈ T, m ∈ M
- Permanent closure: available_{t+1,m} ≤ available_{t,m}, ∀ t ∈ T \ {max(T)}, m ∈ M
