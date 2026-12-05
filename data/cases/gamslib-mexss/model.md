Sets
- I: steel plants (data/plants.csv: plant)
- J: domestic markets (data/markets.csv: market)
- C: commodities (data/commodities.csv: commodity), partitioned into CR (role = raw), CI (role = intermediate), CF (role = final)
- P: production processes (data/capacity_utilization.csv: process)
- M: productive units (data/capacity_utilization.csv: unit)

Parameters
- a_{cp}: input-output coefficient of commodity c in process p (io_coefficients.csv: coefficient; 0 if absent)
- b_{mp}: capacity utilization of unit m by process p (capacity_utilization.csv: utilization; 0 if absent)
- k_{mi}: capacity of unit m at plant i (unit_capacities.csv: capacity; 0 if absent)
- D_0, rse, eb, α_0, α_1 (parameters.csv: total_final_demand, raw_steel_equivalence_pct, export_bound, rail_fixed_cost, rail_rate_per_km)
- dd_j: demand share percentage of market j (markets.csv: demand_share_pct)
- d_{cj} = D_0 · (1 + rse/100) · (dd_j/100): final-product demand at market j, ∀ c ∈ CF, j ∈ J
- rd_{ij}, rd^v_j, rd^e_i: rail distances (rail_distances.csv: distance_km; markets.csv: import_distance_km; plants.csv: export_distance_km)
- μ^f_{ij} = (α_0 + α_1 rd_{ij}) if rd_{ij} > 0 else 0; μ^v_j = (α_0 + α_1 rd^v_j) if rd^v_j > 0 else 0; μ^e_i = (α_0 + α_1 rd^e_i) if rd^e_i > 0 else 0
- pd_c, pv_c, pe_c: domestic, import, and export unit prices (commodities.csv: domestic_price, import_price, export_price)

Variables (≥ 0, continuous)
- z_{pi}: activity level of process p at plant i, ∀ p ∈ P, i ∈ I
- x_{cij}: shipment of final product c from plant i to market j, ∀ c ∈ CF, i ∈ I, j ∈ J
- u_{ci}: domestic purchase of raw material c at plant i, ∀ c ∈ CR, i ∈ I
- v_{cj}: import of final product c to market j, ∀ c ∈ CF, j ∈ J
- e_{ci}: export of final product c from plant i, ∀ c ∈ CF, i ∈ I

Objective
- min Σ_{c∈CR} Σ_{i∈I} pd_c · u_{ci} + Σ_{c∈CF} Σ_{i∈I} Σ_{j∈J} μ^f_{ij} · x_{cij} + Σ_{c∈CF} Σ_{j∈J} (pv_c + μ^v_j) · v_{cj} + Σ_{c∈CF} Σ_{i∈I} (μ^e_i − pe_c) · e_{ci}

Constraints
- Final-product balance: Σ_{p∈P} a_{cp} · z_{pi} − Σ_{j∈J} x_{cij} − e_{ci} ≥ 0, ∀ c ∈ CF, i ∈ I
- Intermediate balance: Σ_{p∈P} a_{cp} · z_{pi} ≥ 0, ∀ c ∈ CI, i ∈ I
- Raw-material balance: Σ_{p∈P} a_{cp} · z_{pi} + u_{ci} ≥ 0, ∀ c ∈ CR, i ∈ I
- Productive unit capacity: Σ_{p∈P} b_{mp} · z_{pi} ≤ k_{mi}, ∀ m ∈ M, i ∈ I
- Market demand requirement: Σ_{i∈I} x_{cij} + v_{cj} ≥ d_{cj}, ∀ c ∈ CF, j ∈ J
- Export bound: Σ_{i∈I} e_{ci} ≤ eb, ∀ c ∈ CF
