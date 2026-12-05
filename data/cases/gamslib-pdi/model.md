Sets
- P: production facilities (data/facilities.csv: facility)
- D: distribution centers (data/distribution_centers.csv: center)
- C: customer zones (data/customer_zones.csv: zone)
- M: months in chronological order, m_last the final month, m−1 the preceding month (data/months.csv: month)
- PD ⊆ P × D: allowed facility-to-center links (data/first_echelon_costs.csv: facility, center)
- DC ⊆ D × C: allowed center-to-zone links (data/second_echelon_costs.csv: center, zone)

Parameters
- L_p, U_p, O_p: minimum normal, maximum normal, and maximum overtime production at facility p (facilities.csv: min_prod, max_prod, over_prod)
- c^0_p, o^0_p: base normal and base overtime unit production costs at facility p (facilities.csv: prod_cost, over_cost)
- Δ^n_m, Δ^o_m: monthly normal and overtime unit cost increments (months.csv: normal_cost_add, overtime_cost_add)
- pc_{pm} = c^0_p + Δ^n_m, pco_{pm} = o^0_p + Δ^o_m: monthly normal and overtime unit production costs
- K_d, hc_d: maximum monthly handling capacity and unit holding cost at center d (distribution_centers.csv: max_invent, hold_cost)
- d^min_c, d^max_c, r_c: minimum demand, maximum demand, and base unit revenue at zone c (customer_zones.csv: min_demand, max_demand, revenue)
- φ_m: revenue multiplier in month m (months.csv: revenue_factor)
- f_{pd}: first-echelon shipping cost per unit on (p,d) ∈ PD (first_echelon_costs.csv: unit_cost)
- g_{dc}: second-echelon shipping cost per unit on (d,c) ∈ DC (second_echelon_costs.csv: unit_cost)
- S_min, α_0: minimum final-month inventory and fixed profit offset (parameters.csv: min_final_inventory, fixed_profit_offset)

Variables
- x_{pdm} ≥ 0, continuous: units shipped from facility p to center d in month m, ∀ (p,d) ∈ PD, m ∈ M
- y_{dcm} ≥ 0, continuous: units shipped from center d to zone c in month m, ∀ (d,c) ∈ DC, m ∈ M
- pn_{pm} ∈ [L_p, U_p], continuous: normal-shift production at facility p in month m, ∀ p ∈ P, m ∈ M
- po_{pm} ∈ [0, O_p], continuous: overtime production at facility p in month m, ∀ p ∈ P, m ∈ M
- h_{dm} ∈ [0, K_d], continuous: total units handled at center d in month m, ∀ d ∈ D, m ∈ M
- s_{dm} ≥ 0 (with s_{d,m_last} ≥ S_min), continuous: ending storage at center d in month m, ∀ d ∈ D, m ∈ M
- dm_c ∈ [d^min_c, d^max_c], continuous: constant monthly delivery level to customer zone c, ∀ c ∈ C

Objective
- max α_0 + Σ_{m∈M} Σ_{(d,c)∈DC} (φ_m · r_c − g_{dc}) · y_{dcm} − Σ_{m∈M} Σ_{(p,d)∈PD} f_{pd} · x_{pdm} − Σ_{p∈P} Σ_{m∈M} (pc_{pm} · pn_{pm} + pco_{pm} · po_{pm}) − Σ_{d∈D} Σ_{m∈M} hc_d · s_{dm}

Constraints
- Production balance: pn_{pm} + po_{pm} − Σ_{d:(p,d)∈PD} x_{pdm} = 0, ∀ p ∈ P, m ∈ M
- Inventory arrival / handling balance: h_{dm} − s_{d,m−1} − Σ_{p:(p,d)∈PD} x_{pdm} = 0, ∀ d ∈ D, m ∈ M (with s_{d,0} = 0 before the first month)
- Storage / outbound balance: s_{dm} − h_{dm} + Σ_{c:(d,c)∈DC} y_{dcm} = 0, ∀ d ∈ D, m ∈ M
- Customer demand balance: Σ_{d:(d,c)∈DC} y_{dcm} − dm_c = 0, ∀ c ∈ C, m ∈ M
