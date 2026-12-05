Sets
- T: ordered planning time periods (data/periods.csv: period), with first period t_1 and predecessor p(t) for t ∈ T ∖ {t_1}

Parameters
- d_t ≥ 0: customer demand in period t (data/periods.csv: demand), ∀ t ∈ T
- i_0: initial inventory before period t_1 (data/parameters.csv: initial_inventory)
- c ≥ 0: fixed setup cost per active production period (data/parameters.csv: setup_cost)
- h^+ ≥ 0: holding cost per unit of end-of-period on-hand inventory (data/parameters.csv: holding_cost)
- h^− ≥ 0: shortage cost per unit of end-of-period backlogged demand (data/parameters.csv: shortage_cost)
- P > 0: maximum production quantity per period (data/parameters.csv: max_production)

Variables
- y_t ∈ {0,1}, binary: 1 if production is set up in period t (0 otherwise), ∀ t ∈ T
- x_t ≥ 0, continuous: production quantity in period t, ∀ t ∈ T
- i_t ∈ ℝ, continuous (free): net inventory level at the end of period t, ∀ t ∈ T
- i^+_t ≥ 0, continuous: on-hand inventory surplus at the end of period t, ∀ t ∈ T
- i^−_t ≥ 0, continuous: backlogged shortage quantity at the end of period t, ∀ t ∈ T

Objective
- min Σ_{t ∈ T} (c · y_t + h^+ · i^+_t + h^− · i^−_t)

Constraints
- Initial period inventory balance: i_{t_1} − x_{t_1} = i_0 − d_{t_1}
- Intertemporal inventory balance: i_t − i_{p(t)} − x_t = −d_t, ∀ t ∈ T ∖ {t_1}
- Surplus–shortage split: i_t − i^+_t + i^−_t = 0, ∀ t ∈ T
- Setup-linked production capacity: x_t − P · y_t ≤ 0, ∀ t ∈ T
