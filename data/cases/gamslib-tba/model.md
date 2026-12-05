Sets
- P: ordered pools with 1-based ord(p) (pools.csv: pool); C3 = {p ∈ P : is_class3=1}
- I: TBA contracts (tbas.csv: tba); L: ordered lots with 1-based ord(l) (lots.csv: lot)

Parameters
- o_p, a_p, sc_p (pools.csv: original_value, adjusted_value, split_cost); Q_i, sp_i, mp_i, ν_i, K_i (tbas.csv: quantity, selling_price, market_price, variation, max_pools)
- h = head, st = steps, par = price_par, L_std = std_lot, L_mid = mid_lot, δ_sm = sm_pen, δ_md = md_pen (parameters.csv)
- ls_{i,l} = min(L_std, Q_i − Σ_{l': ord(l')<ord(l)} ls_{i,l'}); active lot pairs Q = {(i,l) ∈ I×L : ls_{i,l} > 0}, N = |Q|
- For q = (i,l) ∈ Q: ls_q = ls_{i,l}, ν_q = ν_i, g_q = (sp_i − mp_i)/par, P_q = K_i − δ_sm if ls_q < L_mid else (K_i − δ_md if ls_q < L_std else K_i)
- tl_p = (o_p − h·𝟙[o_p > h]) mod st, PT = {p ∈ P : tl_p > 0}; M_pq = ⌊max(0, ((1+ν_q)ls_q·o_p/a_p − h)/st)⌋; MB_p = ⌊max(0, o_p − h)/st⌋

Variables
- v_pq ≥ 0 (P×Q), b_p ≥ 0 (P), continuous
- z_pq, u0_pq ∈ {0,1} (P×Q); ut_pq ∈ {0,1} (PT×Q); zb1_p, zb2_p, u0b_p, s_p ∈ {0,1} (P); ubt_p ∈ {0,1} (PT)
- w_q, f1_q, f2_q ∈ {0,1} (Q); u_pq ∈ {0,…,M_pq} integer (P×Q); ub_p ∈ {0,…,MB_p} integer (P)

Objective
- max Σ_{p∈P} Σ_{q∈Q} g_q · v_pq − Σ_{p∈P} sc_p · s_p

Constraints
- (1−ν_q)ls_q w_q ≤ Σ_{p∈P} v_pq ≤ (1+ν_q)ls_q w_q, Σ_{p∈P∖C3} v_pq ≥ w_q, ∀ q ∈ Q
- Σ_{q∈Q} v_pq + b_p = a_p, ∀ p ∈ P
- (o_p/a_p)v_pq = h·u0_pq + st·u_pq + tl_p·ut_pq (PT), u_pq ≤ M_pq u0_pq ∀ p ∈ P, q ∈ Q; ut_pq ≤ u0_pq ∀ p ∈ PT, q ∈ Q
- (o_p/a_p)b_p = h·u0b_p + st·ub_p + tl_p·ubt_p (PT), ub_p ≤ MB_p u0b_p ∀ p ∈ P; ubt_p ≤ u0b_p, Σ_{q∈Q} ut_pq + ubt_p ≤ 1 ∀ p ∈ PT
- v_pq ≤ (1+ν_q)ls_q z_pq ∀ p ∈ P, q ∈ Q; zb1_p + b_p/a_p ≥ 1, zb2_p − b_p/a_p ≥ 0, Σ_{q∈Q} z_pq + zb1_p + zb2_p − N·s_p ≤ 2 ∀ p ∈ P
- 2ν_q ls_q f1_q − v_pq ≥ −(1−ν_q)ls_q ∀ p ∈ P, q ∈ Q; 2ν_q ls_q f2_q − v_pq − v_{p',q} ≥ −(1−ν_q)ls_q ∀ ord(p)<ord(p'), q ∈ Q
- Σ_{p∈P} z_pq ≤ P_q, Σ_{p∈P} z_pq + P_q f1_q ≤ 1 + P_q, Σ_{p∈P} z_pq + P_q f2_q ≤ 2 + P_q ∀ q ∈ Q
