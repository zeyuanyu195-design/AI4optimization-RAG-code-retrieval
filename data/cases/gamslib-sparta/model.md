Sets
- T: ordered planning years t_0, t_1, …, t_{|T|−1} (data/periods.csv: year)
- L: enlistment contract options (data/enlistments.csv: enlistment)

Parameters
- infl_t: inflation index in year t (data/periods.csv: inflation_index)
- req_t: minimum active-duty troop requirement in year t (data/periods.csv: troop_requirement)
- d_l: service duration in years of contract option l (data/enlistments.csv: duration_years)
- clen_l: base service cost per unit recruited under option l (data/enlistments.csv: base_cost)

Variables
- x_{t,l} ≥ 0, continuous: recruits enlisted in year t under contract option l, ∀ t ∈ T, l ∈ L
- e_t ≥ req_t, continuous: total active-duty enlisted soldiers in year t, ∀ t ∈ T

Objective
- min Σ_{t∈T} Σ_{l∈L} infl_t · clen_l · x_{t,l}

Constraints
- Troop stock balance (at ordered index h ∈ {0, …, |T|−1}, t = t_h):
  e_{t_h} − I(h > 0) · e_{t_{h−1}} − Σ_{l∈L} x_{t_h,l} + Σ_{l∈L : h ≥ d_l} x_{t_{h−d_l},l} = 0, ∀ h ∈ {0, …, |T|−1}
