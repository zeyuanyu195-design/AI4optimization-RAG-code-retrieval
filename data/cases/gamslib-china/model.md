Sets
- CA (commodities.csv): C, G, CU, CP, CS, CF via groups C, G, U, P, S, F
- SS = {(s,normal)} ∪ {(s,high) : high_ok=1} (mcp.csv); T (periods.csv); P (pig_io.csv); EN (nutrients.csv)

Parameters
- Lp, Lu, μ, γ, Q, L0, kc, hdr, αc, αo, β, ρr, θ (parameters.csv); m_sc (mcp.csv); m_e (nutrients.csv); nup_ae (upland_req.csv)
- y_c = yield_jin_c/(1000γ), cc_c, st_c, pr_a, qs_a, yu_a, pp_a, pu_a, cf_f, chc_c, chq_a, cha_a, pct_cn, sp_c, sk_c, inr_c, iwr_c (commodities.csv)
- pa_a = (αc if a∈C else αo)pr_a; cx_s = Σ_C cc_c m_sc; sc_s = 0.001 Σ_C chc_c m_sc; l_ts = Σ_C gongs_tc m_sc/days_t (labor.csv)
- cp_p, pio_ap (pig_io.csv); enc_fe = Σ_nh util_fnhe pct_fnh/100 (fert_nutrients.csv); cr_af (recipes.csv; cr_ff=1 if unreciped)
- o_cn = pct_cn y_c/100; fq_ce = [hdr(o_cn−o_cn inr_c), o_cn inr_c, o_cn, o_cp(1−sp_c), o_ck(1−sk_c)−iwr_c kc/(10^6μ)] on EN
- sy_csf = y_c(β if high else 1)m_sc; sy_straw,sf = Σ_{c≠er} st_c sy_csf (er=e-rice); sy_rapes-c,sf = ρr sy_rapeseed,sf
- sr_sef = Σ_C fq_ce(m_e if high else 1)m_sc − st_er sy_er,sf(enc_c-straw,e/100)m_s,er

Variables (≥ 0 continuous)
- x_sf ∀ SS; u_a ∀ CU; p_k ∀ P; g_c ∀ G; f_i ∀ CF; b_a ≤ pu_a (pu_a>0) ∀ CP; s_a ≥ qs_a, a_a ≥ 0 ∀ CS

Objective
- max Σ_CS(pr_a s_a + pa_a a_a) − Σ_SS cx_s x_sf − Σ_P cp_k p_k − Σ_CF cf_i f_i − Σ_CP pp_a b_a

Constraints
- Σ_SS sy_asf x_sf + Σ_P pio_ak p_k + b_a(CP) + (Σ_G g_c if g-feed else −g_a(G)) + yu_a u_a(CU) − (s_a+a_a)(CS) − Σ_CF cr_ai f_i ≥ 0 ∀ active a∈CA
- Σ_SS l_ts x_sf ≤ (1+adj_t)L0 ∀ t∈T; Σ_SS sr_sef x_sf + 0.001 Σ_CU nup_ae u_a − 0.01 Σ_CF enc_ie f_i ≤ 0 ∀ e∈EN
- Σ_SS sc_s x_sf + Σ_CS(chq_a s_a + cha_a a_a) − b_amm-bi ≥ 0; Σ_SS x_sf ≤ Lp; Σ_CU u_a ≤ Lu; Σ_SS((1−θ)m_s,gm-seeds − θ m_s,g-manure)x_sf ≥ 0; Σ_G s_c ≥ Q
