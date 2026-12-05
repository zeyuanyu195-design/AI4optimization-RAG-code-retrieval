Sets
- S: demand scenarios (data/scenarios.csv: scenario)
- T: ordered planning periods (data/periods.csv: period), with 1-based ordinal ord(t) ∈ {1, …, |T|}
- J: modular expansion component types (data/components.csv: component)

Parameters
- c_j: capacity size added per unit of component j (data/components.csv: capacity_size)
- p_j: unit purchase cost of component j (data/components.csv: capacity_cost)
- di_{s,t}: demand increment in scenario s and period t (data/demand_increments.csv: increment)
- d_{t,s} = Σ_{τ ∈ T : ord(τ) ≤ ord(t)} di_{s,τ}: cumulative demand in period t under scenario s, ∀ t ∈ T, s ∈ S
- β: per-period discount base (data/parameters.csv: discount_base)
- dis_t = β^{ord(t) − 1}: discount factor in period t, ∀ t ∈ T
- w: shortage penalty weight (data/parameters.csv: shortage_penalty)

Variables
- x_{j,t} ∈ ℤ_{≥0}, integer: number of modules of component j installed in period t, ∀ j ∈ J, t ∈ T
- z_s ≥ 0, continuous: maximum capacity shortage over the horizon in scenario s, ∀ s ∈ S
- cap_t ∈ ℝ, continuous: cumulative installed capacity in period t, ∀ t ∈ T

Objective
- min Σ_{j∈J} Σ_{t∈T} dis_t · p_j · x_{j,t} + (w / |S|) · Σ_{s∈S} z_s

Constraints
- Capacity accumulation (capbal): cap_t − I(ord(t) > 1) · cap_{prev(t)} − Σ_{j∈J} c_j · x_{j,t} = 0, ∀ t ∈ T
- Scenario demand coverage (dembal): cap_t + z_s ≥ d_{t,s}, ∀ t ∈ T, s ∈ S
