Sets
- D: depots (depots.csv: depot), partitioned into RD = {d ∈ D : is_repair_d = 1} and NRD = {d ∈ D : is_repair_d = 0}
- T = {0, …, 5}: cyclic working days (demands.csv: day), with time shifts modulo |T| = 6
- R: rental durations in days (rental_durations.csv: rent_days)
- A = {(d, d') ∈ D × D : d ≠ d'}: inter-depot transfer arcs

Parameters
- K_d: daily repair capacity (depots.csv: repair_capacity); dem_dt: rental demand (demands.csv: demand)
- q_r, m_r, πsame_r, πoth_r: duration share, marginal cost, same-depot price, other-depot price (rental_durations.csv)
- p_dd', c_dd': return share and transfer cost (depot_pairs.csv: pct_return, transfer_cost)
- c_own, f_dmg, α_u, α_d: weekly_ownership_cost, expected_damage_fee, pct_undamaged, pct_damaged (parameters.csv)
- v_d = Σ_{r∈R} q_r [p_dd (πsame_r − m_r + f_dmg) + Σ_{d'≠d} p_dd' (πoth_r − m_r + f_dmg)]: expected net rental margin at depot d

Variables (continuous)
- n ≥ 0: total fleet owned; 0 ≤ tr_dt ≤ dem_dt: cars rented; 0 ≤ rp_dt ≤ K_d: cars repaired (∀ d ∈ D, t ∈ T)
- nu_dt, nd_dt, eu_dt, ed_dt ≥ 0: start-of-day and end-of-day undamaged and damaged stocks (∀ d ∈ D, t ∈ T)
- tu_dd't, td_dd't ≥ 0: undamaged and damaged cars transferred from d to d' on day t (∀ (d, d') ∈ A, t ∈ T)

Objective
- max Σ_{d∈D} Σ_{t∈T} v_d · tr_dt − Σ_{(d,d')∈A} Σ_{t∈T} c_dd' · (tu_dd't + td_dd't) − c_own · n

Constraints
- Undamaged inflow (NRD): Σ_{d'∈D, r∈R} α_u p_d'd q_r tr_{d',(t−r) mod 6} + Σ_{d'≠d} tu_{d',d,(t−1) mod 6} + eu_{d,(t−1) mod 6} = nu_dt, ∀ d ∈ NRD, t ∈ T
- Undamaged inflow (RD): Σ_{d'∈D, r∈R} α_u p_d'd q_r tr_{d',(t−r) mod 6} + Σ_{d'≠d} tu_{d',d,(t−1) mod 6} + rp_{d,(t−1) mod 6} + eu_{d,(t−1) mod 6} = nu_dt, ∀ d ∈ RD, t ∈ T
- Undamaged outflow: tr_dt + Σ_{d'≠d} tu_dd't + eu_dt = nu_dt, ∀ d ∈ D, t ∈ T
- Damaged inflow (NRD): Σ_{d'∈D, r∈R} α_d p_d'd q_r tr_{d',(t−r) mod 6} + ed_{d,(t−1) mod 6} = nd_dt, ∀ d ∈ NRD, t ∈ T
- Damaged outflow (NRD): Σ_{d'∈RD} td_dd't + ed_dt = nd_dt, ∀ d ∈ NRD, t ∈ T
- Damaged inflow (RD): Σ_{d'∈D, r∈R} α_d p_d'd q_r tr_{d',(t−r) mod 6} + Σ_{d'≠d} td_{d',d,(t−1) mod 6} + ed_{d,(t−1) mod 6} = nd_dt, ∀ d ∈ RD, t ∈ T
- Damaged outflow (RD): rp_dt + Σ_{d'∈NRD} td_dd't + ed_dt = nd_dt, ∀ d ∈ RD, t ∈ T
- Fleet accounting: Σ_{d∈D} [q_3 tr_{d,0} + (q_2 + q_3) tr_{d,1} + nu_{d,2} + nd_{d,2}] = n
