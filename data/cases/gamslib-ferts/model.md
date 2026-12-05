Sets
- C (`commodities.csv`): final products CF (`is_final=1`), raw inputs CR (`is_raw=1`); I (`plants.csv`); J (`demand.csv`); M, P (`capacity_utilization.csv: unit, process`)
- MP = {(m,i) : k_mi > 0}, EX (`process_exclusions.csv`), PP = {(p,i) ∉ EX : ∀m, b_mp ≠ 0 ⇒ (m,i) ∈ MP}
- CP⁺ = {(c,i) : ∃(p,i) ∈ PP, a_cp > 0}, CP⁻ = {(c,i) : ∃(p,i) ∈ PP, a_cp < 0}
- CD = {(c,i) ∈ (CR×I)∩CP⁻ : pd_ic > 0}, CRᵢ = {(c,i) ∈ (CR×I)∩CP⁻ : pv_c > 0}, DJ = {(c,j) ∈ CF×J : d_jc > 0}

Parameters
- df, er, ut, rf, rk, bf, bk (`parameters.csv`); pv_c, pm_c (`commodities.csv: import_price_usd, misc_cost_le`); d_jc (`demand.csv: demand_ktpy`)
- rd_jo (`road_distances.csv: distance_km`); bg_i, rdk_i (`plants.csv: barge_km, road_km`); a_cp (`io_coefficients.csv: coeff`); b_mp (`capacity_utilization.csv: coeff`)
- k_mi = df · dc_im (`design_capacity.csv: capacity_tpd`); pd_ic (`domestic_prices.csv: price_le`, set to pm_c on c ∈ CR with pm_c > 0)
- μf_ij = [rd_ji > 0](rf + rk · rd_ji), μv_j = [rd_{j,abu-kir} > 0](rf + rk · rd_{j,abu-kir}), μr_i = [bg_i > 0](bf + bk · bg_i) + [rdk_i > 0](rf + rk · rdk_i)

Variables (≥ 0 continuous)
- z_pi ∀(p,i) ∈ PP; xf_cij ∀(c,i) ∈ CP⁺ (c ∈ CF), j ∈ J; vf_cj ∀c ∈ CF, j ∈ J; vr_ci ∀(c,i) ∈ CRᵢ; u_ci ∀(c,i) ∈ CD

Objective
- min Σ_CD pd_ic u_ci + Σ_{CF×J} (Σ_{i:(c,i)∈CP⁺} μf_ij xf_cij + (μv_j + er · pv_c) vf_cj) + Σ_{CRᵢ} (μr_i + er · pv_c) vr_ci

Constraints
- Σ_{i:(c,i)∈CP⁺} xf_cij + [pv_c > 0] vf_cj ≥ d_jc, ∀(c,j) ∈ DJ
- Σ_{p:(p,i)∈PP} a_cp z_pi + [(c,i)∈CRᵢ] vr_ci + [(c,i)∈CD] u_ci - [c∈CF ∧ (c,i)∈CP⁺] Σ_J xf_cij ≥ 0, ∀active (c,i) ∈ C×I
- Σ_{p:(p,i)∈PP} b_mp z_pi ≤ ut · k_mi, ∀(m,i) ∈ MP
