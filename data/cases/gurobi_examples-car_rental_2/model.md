Sets
- D: depots (depots.csv: depot), partitioned into RD = {d : is_repair_d = 1} and NRD = {d : is_repair_d = 0}
- T = {0, …, 5}: cyclic working days (demands.csv: day, mod 6); R: rental durations (rental_durations.csv: rent_days)
- A = {(d, d') ∈ D × D : d ≠ d'}: transfer arcs; E: expansion options (expansion_options.csv: option), E_d = {e ∈ E : depot_e = d}, P = {(e, e') : requires_option_e = e'}

Parameters
- K0_d: base repair capacity (depots.csv: base_repair_capacity); dem_dt: rental demand (demands.csv: demand)
- q_r, m_r, πsame_r, πoth_r: duration share, marginal cost, same/other-depot price (rental_durations.csv)
- p_dd', c_dd': return share and transfer cost (depot_pairs.csv: pct_return, transfer_cost)
- ΔK_e, F_e: added daily capacity and weekly fixed cost of option e (expansion_options.csv: added_capacity, weekly_cost)
- c_own, f_dmg, α_u, α_d, E_max: weekly_ownership_cost, expected_damage_fee, pct_undamaged, pct_damaged, max_expansions (parameters.csv)
- v_d = Σ_{r∈R} q_r [p_dd (πsame_r − m_r + f_dmg) + Σ_{d'≠d} p_dd' (πoth_r − m_r + f_dmg)]

Variables
- n ≥ 0, 0 ≤ tr_dt ≤ dem_dt, nu_dt, nd_dt, eu_dt, ed_dt ≥ 0 (continuous, ∀ d ∈ D, t ∈ T)
- rp_dt ≥ 0 continuous (∀ d ∈ D, t ∈ T), with rp_dt = 0 ∀ d ∈ NRD, t ∈ T
- tu_dd't, td_dd't ≥ 0 continuous (∀ (d, d') ∈ A, t ∈ T); z_e ∈ {0, 1} binary (∀ e ∈ E)

Objective
- max Σ_{d∈D, t∈T} v_d tr_dt − Σ_{(d,d')∈A, t∈T} c_dd' (tu_dd't + td_dd't) − Σ_{e∈E} F_e z_e − c_own n

Constraints
- Undamaged inflow: Σ_{d'∈D, r∈R} α_u p_d'd q_r tr_{d',(t−r) mod 6} + Σ_{d'≠d} tu_{d',d,(t−1) mod 6} + rp_{d,(t−1) mod 6}·𝟙_{d∈RD} + eu_{d,(t−1) mod 6} = nu_dt, ∀ d ∈ D, t ∈ T
- Undamaged outflow: tr_dt + Σ_{d'≠d} tu_dd't + eu_dt = nu_dt, ∀ d ∈ D, t ∈ T
- Damaged inflow: Σ_{d'∈D, r∈R} α_d p_d'd q_r tr_{d',(t−r) mod 6} + Σ_{d'≠d} td_{d',d,(t−1) mod 6}·𝟙_{d∈RD} + ed_{d,(t−1) mod 6} = nd_dt, ∀ d ∈ D, t ∈ T
- Damaged outflow: Σ_{d'∈RD} td_dd't + ed_dt = nd_dt (∀ d ∈ NRD, t ∈ T); rp_dt + Σ_{d'∈NRD} td_dd't + ed_dt = nd_dt (∀ d ∈ RD, t ∈ T)
- Fleet accounting: Σ_{d∈D} [q_3 tr_{d,0} + (q_2 + q_3) tr_{d,1} + nu_{d,2} + nd_{d,2}] = n
- Repair capacity & expansion logic: rp_dt ≤ K0_d + Σ_{e∈E_d} ΔK_e z_e (∀ d ∈ RD, t ∈ T); z_e' ≥ z_e ∀ (e, e') ∈ P; Σ_{e∈E} z_e ≤ E_max
