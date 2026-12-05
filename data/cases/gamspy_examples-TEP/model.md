Sets
- B: buses i, j ∈ B (data/buses.csv: bus), with slack subset S = {i ∈ B : is_slack = 1}
- G: generating units g ∈ G (data/generators.csv: generator), with bus-generator connection map GB ⊆ B × G (data/generators.csv: bus, generator)
- K: ordered parallel circuit slots k ∈ K (data/circuits.csv: circuit), with first slot k_1
- E: symmetric directed corridor pairs (i, j) ∈ E formed from undirected rows (from_bus, to_bus) and their reversals (to_bus, from_bus) in data/branches.csv

Parameters
- S_base, Y, H, V_LS, C_scale, δ_max, Φ_M: base MVA, planning years, hours per year, load-shedding penalty per p.u.-hour, USD per million USD, phase-angle bound, and big-M angle span (data/parameters.csv)
- Pd_i: demand at bus i in MW (data/buses.csv: demand_mw)
- c_g, Pmin_g, Pmax_g: marginal generation cost, minimum output, and maximum output of unit g (data/generators.csv: cost_per_mwh, pmin_mw, pmax_mw)
- x_{ij}, L_{ij}, inv_{ij}, stat_{ij}: symmetrical corridor reactance, thermal limit in MW, investment cost per circuit, and existing first-circuit status for (i, j) ∈ E (data/branches.csv: reactance_pu, limit_mw, investment_cost_musd, existing_status)
- b_{ij} = 1 / x_{ij}: susceptance of corridor (i, j) ∈ E; M = max_{(i,j)∈E} (b_{ij} · Φ_M)

Variables
- Pg_g ∈ [Pmin_g / S_base, Pmax_g / S_base], continuous: per-unit generation of unit g, ∀ g ∈ G
- LS_i ∈ [0, Pd_i / S_base], continuous: per-unit load shedding at bus i, ∀ i ∈ B
- δ_i ∈ [-δ_max, δ_max] (fixed δ_i = 0 for i ∈ S), continuous: voltage phase angle at bus i, ∀ i ∈ B
- Pij_{i,j,k} ∈ [-L_{ij} / S_base, L_{ij} / S_base], continuous: per-unit directed power flow on corridor (i, j) slot k, ∀ (i, j) ∈ E, k ∈ K
- α_{i,j,k} ∈ {0, 1}, binary: active status of corridor (i, j) slot k, ∀ (i, j) ∈ E, k ∈ K

Objective
- min Y · H · (Σ_{g∈G} S_base · c_g · Pg_g + V_LS · Σ_{i∈B} LS_i) + C_scale · Σ_{(i,j)∈E} Σ_{k∈K : k≠k_1 ∨ stat_{ij}=0} 0.5 · inv_{ij} · α_{i,j,k}

Constraints
- Existing first-circuit fixing: α_{i,j,k_1} = 1, ∀ (i, j) ∈ E with stat_{ij} = 1
- DC power-flow upper disjunction: Pij_{i,j,k} − b_{ij} · (δ_i − δ_j) + M · α_{i,j,k} ≤ M, ∀ (i, j) ∈ E, k ∈ K
- DC power-flow lower disjunction: Pij_{i,j,k} − b_{ij} · (δ_i − δ_j) − M · α_{i,j,k} ≥ −M, ∀ (i, j) ∈ E, k ∈ K
- Thermal flow upper bound: Pij_{i,j,k} − (L_{ij} / S_base) · α_{i,j,k} ≤ 0, ∀ (i, j) ∈ E, k ∈ K
- Thermal flow lower bound: Pij_{i,j,k} + (L_{ij} / S_base) · α_{i,j,k} ≥ 0, ∀ (i, j) ∈ E, k ∈ K
- Bidirectional status symmetry: α_{i,j,k} − α_{j,i,k} = 0, ∀ (i, j) ∈ E, k ∈ K
- Nodal power balance: LS_i + Σ_{g : (i,g)∈GB} Pg_g − Σ_{j : (i,j)∈E} Σ_{k∈K} Pij_{i,j,k} = Pd_i / S_base, ∀ i ∈ B
