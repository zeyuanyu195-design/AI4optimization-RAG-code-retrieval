Sets
- B: network buses (data/buses.csv: bus), with slack subset B_0 = {i ∈ B : is_slack_i = 1}
- G: generating units (data/generators.csv: generator), with bus-generator incidence G_i = {g ∈ G : bus_g = i}
- E: symmetric directed branch pairs {(u, v), (v, u)} induced by each undirected line {u, v} in data/branches.csv

Parameters
- S_base: system base power in MVA (data/parameters.csv: sbase_mva)
- δ_max: voltage phase-angle bound in radians (data/parameters.csv: max_angle_rad)
- Pd_i: active-power load in MW at bus i (data/buses.csv: load_mw)
- c_g, P^{min}_g, P^{max}_g: marginal cost (\$/MWh) and MW output bounds of generator g (data/generators.csv: cost_per_mwh, pmin_mw, pmax_mw)
- x_{i,j}, F^{max}_{i,j}: series reactance (p.u.) and thermal rating (MW) on directed branch (i, j) ∈ E (symmetric from data/branches.csv: reactance_pu, limit_mw), with susceptance b_{i,j} = 1 / x_{i,j}

Variables
- P^{min}_g / S_base ≤ Pg_g ≤ P^{max}_g / S_base, continuous: per-unit power output of generator g, ∀ g ∈ G
- δ_i, continuous: voltage phase angle (rad) at bus i, fixed at δ_i = 0 for i ∈ B_0 and bounded by −δ_max ≤ δ_i ≤ δ_max for i ∈ B \ B_0
- −F^{max}_{i,j} / S_base ≤ Pij_{i,j} ≤ F^{max}_{i,j} / S_base, continuous: per-unit active-power flow from bus i to bus j, ∀ (i, j) ∈ E

Objective
- min Σ_{g∈G} (c_g · S_base) · Pg_g

Constraints
- DC power flow on branches: Pij_{i,j} − b_{i,j} · (δ_i − δ_j) = 0, ∀ (i, j) ∈ E
- Nodal active-power balance: Σ_{g∈G_i} Pg_g − Σ_{j:(i,j)∈E} Pij_{i,j} = Pd_i / S_base, ∀ i ∈ B
