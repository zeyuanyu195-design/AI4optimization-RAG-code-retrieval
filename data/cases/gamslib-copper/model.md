Sets
- k ∈ {m, s}; I = L_m, J = L_s (locations.csv), N = I∪J; NT: no_tariff=1 (distances.csv)
- C (commodities.csv): C_m, C_s (in_m, in_s=1), roles CIM, CIL, CFR, CFS, CF = CFR∪CFS
- P_k (processes.csv), PM (ore_mine=1), unit u_p, util b_p, scrap price sp_p; U_k (units.csv)
- AC: l∈L_k, c∈C_k (c∉CIL or s0_lc>0); AP: l∈L_k, p∈P_k with CIL inputs in AC

Parameters
- ρ, Y, M, y1, y2, H, Pr, Ps (parameters.csv), σ = ρ(1+ρ)^Y/((1+ρ)^Y−1); a_cp (io_matrix.csv); rc_ip = 1000·res_ip/H (reserves.csv)
- g1_j, g2_j, sg_kl, tr_j, ts_j (locations.csv); s0_lc, d0_jc (region_commodities.csv); cap_lu, op0_lu, fx_lu, vr_lu, hb_lu (units.csv)
- d_jc = d0_jc(1+g1_j/100)^{y1}(1+g2_j/100)^{y2}, sc_lc = s0_lc(1+sg_kl/100)^H, sp_j = Σ_{C_s∩CIL} sc_jc; ω_lu = σ·fx_lu/hb_lu, ν_lu = ω_lu + σ·vr_lu
- op_lp = b_p[(op0_lu/1000 if k=m else op0_lu) − (sp_p/1000) Σ_{CIL} a_cp]; sea_uv = d0_uv − max_w(0, d0_uv−d0_uw−d0_wv), rail_uv (distances.csv)
- f_cuv = [t_fix_c(sea_uv>0) + t_sea_c·sea_uv + t_rail_c·rail_uv]/1000; τ_ij = 0 on NT else Pr·tr_j/10^5; η_jq = 0 if j=q else Ps·ts_q/10^5

Variables
- z_pl ∈ [cap_lu(min_cap_p), rc_lp(PM)] on AP; sr_cl ≥ 0 (≤ sc_lc if k=m) on AC∩CIL
- xi_ciq ≥ 0 (i≠q); xir_ij, xfr_ij, xfs_cjq ≥ 0; h_ul, s_ul ≥ 0, y_ul ∈ {0,1}

Objective
- min Σ(ω_lu s_ul + ν_lu h_ul) + Σ op_lp z_pl + Σ f_ciq xi_ciq + Σ(f_rij + τ_ij)(xir_ij + xfr_ij) + Σ(f_cjq + η_jq) xfs_cjq

Constraints
- Σ_p a_cp z_pi + Σ_{q≠i}(xi_cqi − xi_ciq)(CIM) + sr_ci(CIL) − Σ_j(xfr_ij + xir_ij)(CFR) ≥ 0, ∀ (m,i,c)∈AC
- Σ_p a_cp z_pj + Σ_i xir_ij(CFR) + sr_cj(CIL) − Σ_q xfs_cjq(CFS) ≥ 0, ∀ (s,j,c)∈AC
- Σ_i xfr_ij(CFR) + Σ_q xfs_cqj(CFS) ≥ d_jc ∀ j, c∈CF; Σ_{C_s∩CIL} sr_cj ≤ sp_j ∀ j
- Σ_{u_p=u} b_p z_pl − h_ul ≤ cap_lu, h_ul ≤ M·hb_lu y_ul, h_ul + s_ul ≥ hb_lu y_ul ∀ l, u
