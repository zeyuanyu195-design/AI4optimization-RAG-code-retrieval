Sets
- H = {0..n-1} (periods.csv): T = {1..m} (m = n-2), TB = {0..m}, TA = {1..n-1}; ID (origins.csv): I (D), IM (M), imp (X); S (workforce.csv), un (A)

Parameters
- dt, cy, w6, mpc, dpc, cfdp, c68, i68, s68, r68, mps, g, acc, tlo, tup (parameters.csv); fn_h, fdu_h (periods.csv)
- ro_i, μ_i, es_i, glo_i, gup_i (origins.csv); M_rc, y_u, e0_i, B_ij (accounts.csv); lab_js, σ_js, ssr_js (employment.csv); ls_hs, sst_hs (workforce.csv); dg_sp, ug_sp, chg_slp, inp_slp, lng_p (training.csv)
- Derived a_ijh, b_ijh, k_jh, bk_ih, apc_ih, apz_ih, zmi_hu, lr_sjh, al_h, γ, gs_h, pci, bounds el_ih, eu_ih, zl_h, zu_h, Δe_i, Δz_i

Variables (≥ 0 continuous unless noted)
- x_jh (T), v_jh (TB) ∀j∈I; d_sh, u_sh, q_sh ∀s∈S, h∈TA; k_h (TB); c ≥ -c68/gs_{n-1}
- m_h, a_h, s_h (s_0=s68), zl_h≤z_h≤zu_h, f_h≤fdu_h (T); el_ih≤e_ih≤eu_ih (IM×T)

Objective
- max c68 + c

Constraints
- Σ_I k_j0 v_j0 + k_0 = i68; Σ_T f_h ≤ cfdp; x_jh - dt Σ_{u<h} v_ju ≤ y_j ∀j∈I, h∈T
- B_ih = Σ_I(a_ijh x_jh + b_ijh v_jh) + bk_ih k_h + apc_ih(c68 + gs_h c):
  B_ih + apz_ih z_h + es_i Σ_{u≤h} zmi_hu m_u + e_ih(IM) + μ_i a_h + Σ_S ssr_is u_sh ≤ 0 ∀i∈I, h∈T
  B_imp,h - a_h - z_h = Σ_I k_jh v_jh + k_h - s_h = fn_h + f_h - pci Σ_{u<h} f_u ∀h∈T
- (1-Σ_ID μ_i)a_h = Σ_IM e_ih + Σ_{u≤h} m_u; (1-mps)(s_h-s_{h-1}) - mps γ^(h-1) c ≤ 0 ∀h∈T
- apc_im γ^m c + Σ_I[(γ-1)b_ijm + dt a_ijm]v_jm ≤ -Δe_i - Δz_i ∀i∈I
- R_un,h ≥ 0; R_sh - Σ_p(dg_sp d_ph + sst_hp ug_sp u_ph) - Σ_{u≤h,p,l} chg_slp q_p,u+l - Σ_{p,l} inp_slp q_p,h+l ≤ ls_hs ∀s∈S, h∈TA
