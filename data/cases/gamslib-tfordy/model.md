Sets
- S, K, P, M: species, site classes, processes, mills (species.csv, site_classes.csv, processes.csv, mills.csv)
- AT: ordered age classes, index i (age_classes.csv: age_class); U ⊆ AT (initial_age_distribution.csv)
- TE: ordered extended periods, index b (periods.csv: period); T ⊆ TE (in_planning_horizon = 1, index q)
- C: commodities (commodities.csv: commodity), subsets CL (role = log), CF (role = final)
- W = {(u,t) ∈ U×T : Σ_{s,c} yw > 0}; VP = {(t,e) ∈ T×TE : Σ_{s,c,k} yv > 0}

Parameters
- L_s (land_1000ha); scd_k (share); age_a (age_years); iad_us = pct_us / (100 Σ_a pct_as) (percent)
- μp, μc, Lm, ρ, Δ, A0 (parameters.csv: planting_cost_per_ha, cutting_cost_per_m3, mill_life_years, discount_rate, period_length_years, max_protected_cut_age_years)
- ℓ = round(Lm/Δ); avl(T[q]) = T[max(0,q−ℓ+1)..q]; σ = ρ/(1−(1+ρ)^−Lm); δ_{T[q]} = (1+ρ)^−(Δq)
- yw_tusc = yef_{AT[i+q],sc} for t = T[q], u = AT[i] if i+q < |AT| else 0 (existing_forest_yield.csv: yield_m3_per_ha)
- yv_tesck = ymf_{AT[b−a−1],ksc} for t = T[a], e = TE[b] if (b > a, e ∈ T) or b−a = 3 else 0 (managed_forest_yield.csv: yield_m3_per_ha)
- pd_c (sales_price); pc_p (cost_per_m3_input); a_cp (process_io.csv: coefficient); ν_m (investment_cost_per_m3); b_mp (mill_usage.csv: usage)

Variables (≥ 0 continuous)
- w_skut ∀ s, k, (u,t) ∈ W; v_skte ∀ s, k, (t,e) ∈ VP; r_ce ∀ c ∈ CL, e ∈ TE; z_pt, h_mt, x_ct ∀ t ∈ T

Objective
- max Σ_{t∈T} δ_t [ Σ_{c∈CF} pd_c x_ct − σ Σ_{t'∈avl(t),m} ν_m h_{mt'} − Σ_p pc_p z_pt − μc Σ_{c∈CL} r_ct − μp Σ_{s,k,e} v_skte ]

Constraints
- Δ Σ_t w_skut ≤ iad_us scd_k L_s, ∀ s, k, u ∈ U
- Σ_e v_skte − Σ_u w_skut − Σ_{t'} v_{skt't} ≤ 0, ∀ s, k, t ∈ T
- r_ce − Σ_{s,k} (Σ_t yv_tesck v_skte + Σ_u yw_eusc w_skue) = 0, ∀ c ∈ CL, e ∈ TE
- r_{c,TE[b]} − r_{c,TE[b−1]} ≥ 0, ∀ c ∈ CL, b ≥ 1
- Σ_p a_cp z_pt + r_ct (c ∈ CL) − x_ct (c ∈ CF) ≥ 0, ∀ c ∈ C, t ∈ T
- Σ_p b_mp z_pt − Σ_{t'∈avl(t)} h_{mt'} ≤ 0, ∀ m ∈ M, t ∈ T
- Σ_{s,k} Σ_{(u,T[q])∈W : age_u+Δq ≤ A0} w_{sku,T[q]} = 0
