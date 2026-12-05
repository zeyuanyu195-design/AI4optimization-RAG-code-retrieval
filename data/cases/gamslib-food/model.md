Sets
- M: planning months in chronological order, m_1 first, m_last final, m−1 preceding month (data/months.csv: month)
- P: raw oils (data/oils.csv: oil), partitioned into PV = {p ∈ P : category = vegetable} and PNV = {p ∈ P : category = non_vegetable}, with subset P_req = {p ∈ P : required_with_vegetable = 1}

Parameters
- h_p: hardness of raw oil p (oils.csv: hardness)
- S^0_p: initial stock entering m_1 and required ending stock at m_last for oil p (oils.csv: initial_final_stock)
- c_{mp}: purchase price of raw oil p in month m (oil_costs.csv: cost)
- K_store, U_pv, U_pnv, L_use, N_max, sp, sc, h_min, h_max (parameters.csv: max_storage, max_use_vegetable, max_use_non_vegetable, min_use_per_oil, max_oils_in_blend, sales_price, storage_cost, min_hardness, max_hardness)
- U_p = U_pv if p ∈ PV else U_pnv: per-oil monthly usage upper bound when selected

Variables
- produce_m ≥ 0, continuous: tons of blended product produced and sold in month m, ∀ m ∈ M
- use_{mp} ≥ 0, continuous: tons of raw oil p refined and blended in month m, ∀ m ∈ M, p ∈ P
- buy_{mp} ≥ 0, continuous: tons of raw oil p purchased in month m, ∀ m ∈ M, p ∈ P
- store_{mp} ∈ [0, K_store] for m ≠ m_last and store_{m_last,p} = S^0_p, continuous: tons of raw oil p in storage at the end of month m, ∀ m ∈ M, p ∈ P
- induse_{mp} ∈ {0,1}: 1 if raw oil p is used in month m, ∀ m ∈ M, p ∈ P

Objective
- max Σ_{m∈M} sp · produce_m − Σ_{m∈M} Σ_{p∈P} (c_{mp} · buy_{mp} + sc · store_{mp})

Constraints
- Vegetable refining limit: Σ_{p∈PV} use_{mp} ≤ U_pv, ∀ m ∈ M
- Non-vegetable refining limit: Σ_{p∈PNV} use_{mp} ≤ U_pnv, ∀ m ∈ M
- Blended mass balance: produce_m − Σ_{p∈P} use_{mp} = 0, ∀ m ∈ M
- Minimum hardness: Σ_{p∈P} h_p · use_{mp} − h_min · produce_m ≥ 0, ∀ m ∈ M
- Maximum hardness: Σ_{p∈P} h_p · use_{mp} − h_max · produce_m ≤ 0, ∀ m ∈ M
- Raw oil inventory balance: store_{m−1,p} + buy_{mp} − use_{mp} − store_{mp} = 0, ∀ m ∈ M, p ∈ P (with store_{0,p} = S^0_p)
- Minimum batch usage: use_{mp} − L_use · induse_{mp} ≥ 0, ∀ m ∈ M, p ∈ P
- Usage indicator upper link: use_{mp} − U_p · induse_{mp} ≤ 0, ∀ m ∈ M, p ∈ P
- Cardinality of blend: Σ_{p∈P} induse_{mp} ≤ N_max, ∀ m ∈ M
- Logical vegetable-oil dependency: Σ_{p∈PV} induse_{mp} − |PV| · induse_{mr} ≤ 0, ∀ m ∈ M, r ∈ P_req
