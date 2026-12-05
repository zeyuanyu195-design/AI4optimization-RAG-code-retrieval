Sets
- I: industrial sectors (data/industries.csv: industry)
- H: ordered horizon years (data/years.csv: year), partitioned into active years T = {t ∈ H : is_active = 1} = {t_1, ..., t_K} and post-horizon year t_{K+1} (is_active = 0), with interior active years T_mid = {t_2, ..., t_{K−1}}

Parameters
- s^0_i: initial stock of industry i at the start of t_1 (industries.csv: initial_stock)
- K^0_i: initial annual productive capacity of industry i (industries.csv: initial_capacity)
- d_i: annual exogenous consumption demand of industry i (industries.csv: annual_demand)
- l^P_j: labor requirement per unit of production in industry j (industries.csv: labor_prod)
- l^C_j: labor requirement per unit of extra capacity in industry j (industries.csv: labor_extra_cap)
- a_{i,j}: input of industry i in year t per unit of industry j output in year t+1 (io_coefficients.csv: prod_coeff)
- b_{i,j}: input of industry i in year t per unit of industry j extra capacity in year t+2 (io_coefficients.csv: cap_coeff)
- x_i: static Leontief steady-state output solving x_i − Σ_{j∈I} a_{i,j} · x_j = d_i, ∀ i ∈ I

Variables
- production_{i,t} ≥ 0, continuous (with production_{i,t_1} = 0): output of industry i available in year t, ∀ i ∈ I, t ∈ H
- stock_{i,t} ≥ 0, continuous: ending inventory stock of industry i in year t, ∀ i ∈ I, t ∈ T
- extra_cap_{i,t} ≥ 0, continuous (with extra_cap_{i,t} = 0 for t ∈ {t_1, t_2, t_{K+1}}): permanent capacity addition in industry i effective at the start of year t, ∀ i ∈ I, t ∈ H

Objective
- max Σ_{t∈T} Σ_{j∈I} (l^P_j · production_{j,t} + l^C_j · extra_cap_{j,t})

Constraints
- Initial-year material balance: Σ_{j∈I} a_{i,j} · production_{j,t_2} + Σ_{j∈I} b_{i,j} · extra_cap_{j,t_3} + stock_{i,t_1} = s^0_i − d_i, ∀ i ∈ I
- Intermediate-year material balance: production_{i,t} + stock_{i,t−1} − Σ_{j∈I} a_{i,j} · production_{j,t+1} − Σ_{j∈I} b_{i,j} · extra_cap_{j,t+2} − stock_{i,t} = d_i, ∀ i ∈ I, t ∈ T_mid
- Final-active-year material balance: production_{i,t_K} + stock_{i,t_{K−1}} − Σ_{j∈I} a_{i,j} · production_{j,t_{K+1}} − stock_{i,t_K} = d_i, ∀ i ∈ I
- Steady-state post-horizon production: production_{j,t_{K+1}} ≥ x_j, ∀ j ∈ I
- Productive capacity: production_{j,t} − Σ_{τ∈T: τ≤t} extra_cap_{j,τ} ≤ K^0_j, ∀ j ∈ I, t ∈ T
