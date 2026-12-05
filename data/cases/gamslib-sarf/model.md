Sets
- T: ordered fortnights (periods.csv: period), ord(t) ∈ {1,…,|T|}; C: crops (crops.csv: crop)
- MN: equipment, E = MN∖{self-prop, manual}, M = {is_implement=1}∩E, N = {is_power_source=1}∩E (equipment.csv)
- CW: (c,w) (irrigation_stress.csv); CS: (c,s) (crop_schedules.csv); K: (g,m,n) triples, tasks G (technologies.csv)

Parameters
- cost_u, life_u, op_u, av_u (equipment.csv); h_gmn (technologies.csv: hours); oc_gmn = (op_m + op_n)h_gmn/U
- pm_c = seed_c + fertilize_c + herbicide_c + pesticide_c, p_c, y0_c, w0_c, lim_c, ta_c (crops.csv)
- y_cw = y0_c·yield_mult_cw, wat_cw = w0_c·water_mult_cw (irrigation_stress.csv); lr_cst (labor_requirements.csv: hours)
- ρ, L, lc, wc, hd, wmax, swmin, lf, exs, U (parameters.csv); ag_c = L·lim_c; cap_u = cost_u·ρ(1+ρ)^{life_u}/((1+ρ)^{life_u}−1)
- lu_cts = 1 on ((|T|+end_cs−start_cs) mod |T|)+1 circular fortnights from start_cs; tr_gtcs = [single_period_cgs=ord(t)] + req_cgst (×ta_c·y0_c if transport)
- TP = {(g,t) : ∃(c,s), tr_gtcs>0} ∪ {(spray,t) : (harvest-c,t)∈TP}

Variables
- xc_cs ≥ 0 (CS); xw_cw ≥ 0 (CW); 0 ≤ aw ≤ wmax; sl_c ≥ 0 (sl_wheat ≥ swmin); tk_gtmn ≥ 0 (TP×K; mp_t = tk_{harvest-c,t,cotton-p,self-prop}); eq_u ≥ 0 (MN); em_t ≥ 0 (T)

Objective
- max Σ_C p_c sl_c − Σ_{CS} pm_c xc_cs − wc·aw − Σ_{TP,K} oc_gmn tk_gtmn − Σ_{MN} cap_u eq_u − lc Σ_T em_t

Constraints
- sl_c = Σ_w y_cw xw_cw − [c=cotton]·lf·y0_c Σ_t mp_t, and Σ_s xc_cs = Σ_w xw_cw ≤ ag_c, ∀ c ∈ C; aw = Σ_{CW} wat_cw xw_cw / U
- Σ_{CS} tr_gtcs xc_cs = Σ_{(g,m,n)∈K} tk_gtmn − [g=spray]·exs·mp_t, ∀ (g,t) ∈ TP
- Σ_{CS} lu_cts xc_cs ≤ L, and Σ_{CS} lr_cst xc_cs + Σ_{g,m,n} h_gmn tk_gtmn ≤ hd·em_t, ∀ t ∈ T
- Σ_{g,n} h_gmn tk_gtmn ≤ av_m eq_m ∀ m ∈ M, t ∈ T; Σ_{g,m} h_gmn tk_gtmn ≤ av_n eq_n ∀ n ∈ N, t ∈ T
