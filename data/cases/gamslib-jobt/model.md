Sets
- T: ordered weekly planning periods (data/periods.csv: period), with first period t_0 and predecessor prev(t) for t ≠ t_0

Parameters
- d_t: demand in period t in units (periods.csv: demand)
- si_t: exogenous initial stock inflow in period t in units (periods.csv: initial_stock)
- wi_t: exogenous initial worker inflow in period t in workers (periods.csv: initial_workers)
- sf_t: firing salary surcharge per active worker in period t in dollars (periods.csv: firing_salary)
- ρ: worker productivity in units per worker per period (parameters.csv: worker_productivity)
- α: trainer capability in trainees per trainer (parameters.csv: trainer_capability)
- wage: regular weekly wage in dollars per worker (parameters.csv: weekly_wage)
- c_s: holding cost per unit stored per period in dollars (parameters.csv: storage_cost)
- c_u: shortage penalty per unit of unmet demand per period in dollars (parameters.csv: unmet_demand_penalty)

Variables
- p_t ≥ 0, continuous: production level in period t, ∀ t ∈ T
- s_t ≥ 0, continuous: goods stored at the end of period t, ∀ t ∈ T
- u_t ≥ 0, continuous: unmet demand backlog at the end of period t, ∀ t ∈ T
- w_t ≥ 0, continuous: total active workforce in period t, ∀ t ∈ T
- h_t ≥ 0, continuous: workers hired in period t, ∀ t ∈ T
- f_t ≥ 0, continuous: workers fired in period t, ∀ t ∈ T

Objective
- min Σ_{t∈T} (c_s s_t + c_u u_t + (wage + sf_t) w_t)

Constraints
- Commodity balance (first period t = t_0): s_{t_0} − p_{t_0} − u_{t_0} = si_{t_0} − d_{t_0}
- Commodity balance (subsequent periods t ∈ T ∖ {t_0}): s_t − s_{prev(t)} − p_t + u_{prev(t)} − u_t = si_t − d_t, ∀ t ∈ T ∖ {t_0}
- Workforce balance (first period t = t_0): w_{t_0} − h_{t_0} + f_{t_0} = wi_{t_0}
- Workforce balance (subsequent periods t ∈ T ∖ {t_0}): w_t − w_{prev(t)} − h_t + f_t = wi_t, ∀ t ∈ T ∖ {t_0}
- Production and training capacity: w_t − (1/ρ) p_t − (1 + 1/α) h_t ≥ 0, ∀ t ∈ T
