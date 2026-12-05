Sets
- S: land types (land_types.csv: land_type); SC = {s : is_cropland = 1}, SW = {s : downgrades_to ≠ ∅} with target τ(s)
- C: crops (crops.csv: crop), C_ex = {c : exempts_cropland = 1}
- P: activities; PS = {(p,s) : Σ_c y_{pcs} > 0} (crop_yields.csv: activity, land_type)
- R: livestock regimes (livestock_rations.csv); TM: months (crop_labor.csv); TY: sample years (crop_revenue_history.csv); DR: bundles (consumption_bundles.csv)

Parameters
- L_s (endowment_ha); p_c (price_per_kg); y_{pcs} (yield_kg_per_ha); U_{ps} (crop_limits.csv: max_area_ha)
- tc_p = Σ_k techc_{pk} (technology_costs.csv: cost_per_ha); a_p = 0 if ∃ c ∈ C_ex, s with y_{pcs} > 0 else 1
- rat_r (ration_cost_per_head); lio_{sr} (ha_per_head); lab_{pm} (crop_labor.csv), llab_{mr} (livestock_labor.csv)
- cb_{cd} (tons_per_bundle); crev_{cy} (revenue_per_ha); ravg_c = Σ_{y∈TY} crev_{cy} / |TY|; δ_{cy} = 1000 p_c (crev_{cy}/ravg_c − 1) if ravg_c > 0 else 0
- wf, wt, wp, vsc, W̄, F̄, pliv, vet, dpm, φ (parameters.csv: family_wage_per_month, temp_wage_per_month, perm_wage_per_year, self_consumption_value, working_capital_limit, family_labor_limit, livestock_price, vet_cost_per_head, man_days_per_month, risk_factor)

Variables (≥ 0 continuous)
- xcrop_{ps} (≤ U_{ps}) ∀ (p,s) ∈ PS; xliver_r ∀ r ∈ R; lswitch_s ∀ s ∈ SW; sales_c ∀ c ∈ C; cons_d ∀ d ∈ DR
- flab_m ≤ F̄, tlab_m ∀ m ∈ TM; plab; pdev_y, ndev_y ∀ y ∈ TY

Objective
- max Σ_{c∈C} 1000 p_c sales_c + Σ_{r∈R} (pliv − rat_r − vet) xliver_r + vsc Σ_{d∈DR} cons_d − Σ_{(p,s)∈PS} tc_p xcrop_{ps} − Σ_{m∈TM} (wf · flab_m + wt · tlab_m)/dpm − wp · plab − (φ/|TY|) Σ_{y∈TY} (pdev_y + ndev_y)

Constraints
- [s∈SC] Σ_{p:(p,s)∈PS} a_p xcrop_{ps} + [s∈SW] lswitch_s − Σ_{s'∈SW:τ(s')=s} lswitch_{s'} + Σ_{r∈R} lio_{sr} xliver_r ≤ L_s, ∀ s ∈ S
- Σ_{(p,s)∈PS} (y_{pcs}/1000) xcrop_{ps} − sales_c − Σ_{d∈DR} cb_{cd} cons_d ≥ 0, ∀ c ∈ C
- Σ_{d∈DR} cons_d = 1
- Σ_{(p,s)∈PS} lab_{pm} xcrop_{ps} + Σ_{r∈R} llab_{mr} xliver_r − flab_m − tlab_m − dpm · plab ≤ 0, ∀ m ∈ TM
- Σ_{c∈C} δ_{cy} sales_c − pdev_y + ndev_y = 0, ∀ y ∈ TY
- Σ_{(p,s)∈PS} tc_p xcrop_{ps} + Σ_{r∈R} (rat_r + vet) xliver_r + (wt/dpm) Σ_{m∈TM} tlab_m + wp · plab ≤ W̄
