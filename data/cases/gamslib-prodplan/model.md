Sets
- T = {t_1, …, t_{|T|}}: ordered planning periods, with prev(t) denoting the immediate predecessor of period t for t ≠ t_1 (data/periods.csv: period)

Parameters
- d_t: product demand in period t (periods.csv: demand)
- f: fixed setup cost per period (parameters.csv: setup_cost)
- p: unit production cost (parameters.csv: production_cost)
- h: standard per-unit inventory holding cost (parameters.csv: holding_cost)
- s_0: initial inventory entering period t_1 (parameters.csv: initial_stock)
- h_t: effective holding cost rate in period t, equal to h for t ≠ t_{|T|} and h / 2 for t = t_{|T|}
- M_t: big-M production upper bound in period t, defined as M_{t_1} = Σ_{k∈T} (d_k − s_0) for t = t_1 and M_t = Σ_{k∈T : k≥t} d_k for t ∈ T \ {t_1}

Variables
- x_t ≥ 0, continuous: production quantity in period t, ∀ t ∈ T
- s_t ≥ 0, continuous: ending inventory in period t, ∀ t ∈ T
- y_t ∈ {0, 1}, binary: 1 if the machine is set up for production in period t, 0 otherwise, ∀ t ∈ T

Objective
- min Σ_{t∈T} (f · y_t + p · x_t + h_t · s_t)

Constraints
- Setup linking: x_t − M_t · y_t ≤ 0, ∀ t ∈ T
- First-period stock balance: x_{t_1} − s_{t_1} = d_{t_1} − s_0
- Subsequent-period stock balance: s_{prev(t)} + x_t − s_t = d_t, ∀ t ∈ T \ {t_1}
