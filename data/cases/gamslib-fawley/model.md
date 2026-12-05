Sets
- C (commodities.csv: commodity): crudes CR (is_crude=1), imports CI (is_imported=1), active subset C_act
- CF (final_products.csv: final_product): recipe-blended CFR = {f : ∃(c,r) in recipes.csv}, quality-blended CFQ = CF ∖ CFR
- K, P (units.csv, processes.csv): units and processes with mapping KUSE (process, unit); TR (transfers.csv: transfer)
- REC: active (f, r) pairs in recipes.csv; BPOSS ⊆ CFQ × C (quality_blends.csv); SPEC: rows (f, l, s, m) of quality_specs.csv
- CFM = {(f, weight) : f ∈ CFQ} ∪ {(f, m) : (f, l, s, m) ∈ SPEC, f ∈ CFQ}

Parameters
- sup_c, pb_c, trc_c, gc_c (crudes.csv: supply, price_per_bbl, transport_per_ton, gravity)
- pimp_c, inv_c, g0_c (commodities.csv: import_price, inventory_change, gravity); g_c = gc_c if c ∈ CR else g0_c
- dem_f, pf_f (final_products.csv: demand, price); cap0_k, oc0_k, days_k (units.csv: capacity_kbbl_day, oper_cost_per_bbl, oper_days)
- ap_cp (process_yields.csv: yield); at_ct (transfers.csv: coefficient); rec_fcr (recipes.csv: weight_share)
- prop_cs (properties.csv: value); sp_fls (quality_specs.csv: value); m3tob, pbmg, ppb (parameters.csv: value), ocpb = pbmg · ppb
- ch_{c,weight} = 1, ch_{c,volume} = 1/g0_c if g0_c > 0 else 0
- bp_p = 1 / Σ_{c: ap_cp<0} (−ap_cp · g_c); kp_k = cap0_k · days_k / m3tob; oc_k = oc0_k · m3tob; pcr_c = pb_c · m3tob / gc_c

Variables
- 0 ≤ u_c ≤ sup_c (c ∈ CR); imp_c ≥ 0 (c ∈ CI); z_p ≥ 0 (p ∈ P); 0 ≤ cap_k ≤ kp_k (k ∈ K); trans_t ≥ 0 (t ∈ TR)
- bq_cf ≥ 0 ((f, c) ∈ BPOSS); rb_fr ≥ 0 ((f, r) ∈ REC); q_fm ≥ 0 ((f, m) ∈ CFM); sales_f = dem_f (f ∈ CF); all continuous

Objective
- max Σ_{f∈CF} pf_f · sales_f − Σ_{k∈K} oc_k · cap_k − ocpb · q_{motor-gas,volume} − Σ_{c∈CR} (pcr_c + trc_c) · u_c − Σ_{c∈CI} pimp_c · imp_c

Constraints
- Σ_{p∈P} ap_cp z_p + Σ_{t∈TR} at_ct trans_t + u_c(CR) + imp_c(CI) − Σ_{f:(f,c)∈BPOSS} bq_cf − Σ_{(f,r)∈REC} rec_fcr rb_fr = inv_c, ∀ c ∈ C_act
- cap_k − Σ_{p:(p,k)∈KUSE} bp_p z_p = 0, ∀ k ∈ K
- sales_f − q_{f,weight} = 0 ∀ f ∈ CFQ; sales_f − Σ_{r:(f,r)∈REC} (Σ_{c∈C} rec_fcr) rb_fr = 0 ∀ f ∈ CFR
- q_fm − Σ_{c:(f,c)∈BPOSS} ch_cm bq_cf = 0, ∀ (f, m) ∈ CFM
- Σ_{c:(f,c)∈BPOSS} prop_cs ch_cm bq_cf − sp_fls q_fm ≥ 0 (l = lower) or ≤ 0 (l = upper), ∀ (f, l, s, m) ∈ SPEC
