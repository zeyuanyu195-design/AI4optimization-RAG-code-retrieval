Sets
- T: milestone years in order; v ≤ t: vintage v not later than t (periods.csv)
- B: load blocks by rank; b1 = peak; b' ⪰ b: rank(b') ≥ rank(b) (load_blocks.csv)
- MH, MT: hydro projects, thermal technologies (hydro_plants.csv, thermal_plants.csv: plant)
- E ⊆ (MH∪MT)×T: allowed additions (*_expansion_bounds.csv: plant, year)

Parameters
- y0, ρ, π, r, g: parameters.csv (base_year, interest_rate, peak_reserve_margin, max_hydro_share_of_peak, annual_demand_growth)
- n_t = t − y0, δ_t = (1+ρ)^(−n_t)
- D_bt = round(D0_b (1+g)^{n_t}) (base_year_demand_mw); τ_b = Σ_{b'⪯b} hrs_b' / Σ_{b'} hrs_b' (hours_per_year)
- K0_m, α_m, e_m, o_m, k_m, U_m: init_cap_mw, avail, energy_factor, op_cost, cap_cost, max_new_mw
- σ_m = ρ / (1 − (1+ρ)^(−life_m)) (life_years)
- thermal vintages: o_mv = o_m (1+go_m)^{n_v}, k_mv = k_m (1+gk_m)^{n_v}; hydro k_mv = k_m
- kit_mv = K0_m if v = first year else 0 (thermal)
- L_mv, H_mv: min_addition_mw, max_addition_mw
- C_mt = K0_m + Σ_{v≤t,(m,v)∈E} a_mv (hydro installed capacity)

Variables
- a_mv ∈ [L_mv, H_mv], ∀ (m,v) ∈ E: capacity added
- zh_mbt ≥ 0, ∀ m ∈ MH, b, t; zt_mvbt ≥ 0, ∀ m ∈ MT, v ≤ t, b, t: block output

Objective
- min Σ_t δ_t [ Σ_{(m,v)∈E, v≤t} σ_m k_mv a_mv + Σ_{MH} o_m Σ_b τ_b zh_mbt + Σ_{MT} Σ_{v≤t} o_mv Σ_b τ_b zt_mvbt ]

Constraints
- Demand: Σ_{b'⪰b} (Σ_{MH} zh_mb't + Σ_{MT} Σ_{v≤t} zt_mvb't) ≥ D_bt, ∀ b, t
- Reserve: Σ_{MH} α_m C_mt + Σ_{MT} α_m Σ_{v≤t} (kit_mv + a_mv) ≥ (1+π) D_{b1,t}, ∀ t
- Hydro capacity: Σ_b zh_mbt ≤ α_m C_mt, ∀ m ∈ MH, t
- Hydro energy: Σ_b τ_b zh_mbt ≤ e_m C_mt, ∀ m ∈ MH, t
- Thermal capacity: Σ_b zt_mvbt ≤ α_m (kit_mv + a_mv), ∀ m ∈ MT, v ≤ t, t
- Hydro share: Σ_{MH} C_mt ≤ r D_{b1,t}, ∀ t
- New capacity: Σ_v a_mv ≤ U_m, ∀ m with finite U_m
