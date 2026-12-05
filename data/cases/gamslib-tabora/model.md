Sets
- T: ordered years (periods.csv: period), ord(t) ∈ {1,…,|T|}; A: tree ages (tree_ages.csv: age), ord(a) ∈ {1,…,|A|}
- M: months, cutting subset MC where is_cutting_month = 1 (months.csv); I: annuli (annuli.csv: annulus); C: crops {maize, tobacco} (crops.csv: crop)

Parameters
- yv_a (timber_yield); cc_c, yc_c, pc_c (input_cost, yield_kg_ha, price_tsh_kg), cr_c = yc_c·pc_c; ld_{u,m} (labor_requirements.csv: man_days)
- nfam, sfam, resw, fdmaize, tob, sr, width, ws, whd, wdm, tr, tc, wrc, dwr, labwc, labvc, yw, ρ, matr, π_0, H, S (parameters.csv)
- dmaize = fdmaize·nfam; wr = tob·wrc + dwr·nfam; labor_m = nfam(sfam·wdm − ld_{other,m})
- dist_i = sr − width/2 + ord(i)·width; fa_i = H·π_0·dist_i·width; labw_i = yw·labwc·whd/(whd − 2·dist_i/ws)
- delt_t = (1+ρ)^{−ord(t)}; δ_a = (1+ρ)^{−ord(a)}; vr_t = tr·sr·Σ_{ord(t)+ord(a)>|T|} yv_a·δ_a

Variables
- w_{t,i}, v_t, x_{t,c} ≥ 0; 0 ≤ mat_t (≤ tob at t_1); lc_{t,m} ≥ 0 (m ∈ MC); rev_t, cost_t free, ∀ t ∈ T, i ∈ I, c ∈ C

Objective
- max Σ_{t∈T} delt_t (rev_t − cost_t + vr_t·v_t/S)

Constraints
- yw Σ_{i∈I} w_{t,i} + Σ_{ord(a)<ord(t)} yv_a v_{t−ord(a)} − wrc·x_{t,tobacco} ≥ dwr·nfam, ∀ t ∈ T
- Σ_{t∈T} w_{t,i} ≤ fa_i, ∀ i ∈ I
- ld_{timber-1,m} v_t + ld_{timber-2,m} v_{t−1}(ord(t)>1) + Σ_{c∈C} ld_{c,m} x_{t,c} + lc_{t,m}(m∈MC) ≤ labor_m, ∀ t ∈ T, m ∈ M
- Σ_{m∈MC} lc_{t,m} = Σ_{i∈I} labw_i w_{t,i} + Σ_{ord(a)<ord(t)} labvc·yv_a v_{t−ord(a)}, ∀ t ∈ T
- yc_{maize}(x_{t,maize} + matr·mat_t) ≥ dmaize, ∀ t ∈ T; Σ_{ord(a)≥ord(t)} yv_a v_{t+|T|−ord(a)} ≤ wr, ∀ t ∈ T (ord(t) ≤ |A|)
- mat_t ≤ x_{t−1,tobacco} (ord(t) > 1), mat_t ≤ x_{t,maize}, ∀ t ∈ T
- S·rev_t = Σ_{c∈C} cr_c x_{t,c} + matr·cr_{maize} mat_t; S·cost_t = Σ_{c∈C} cc_c x_{t,c} + tc·v_t + resw·whd Σ_{m∈MC} lc_{t,m} + Σ_{i∈I} tr·yw·dist_i w_{t,i}, ∀ t ∈ T
