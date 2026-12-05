Sets
- T (periods.csv, h=1..|T|), TE (expand=1), TS = {(t,τ)∈TE×TE : τ≤t}; I, J (locations.csv: kind=p, m)
- M (mines.csv, commodity c_m), Q = {1..n_levels}, G = {1..4}; U (units.csv), UE (expand=1)
- C (commodities.csv): roles CM, CR, IN, CI, CF; P (processes.csv), PI (is_iron=1), unit u_p, util b_p

Parameters
- θ, dt, rse, gd, eu, rf, rv, ζ, ρ, rlev, iron, n_levels, s3, s4, pen4 (parameters.csv); δ_t = (1+ρ)^{−θh}, σ = ρ/(1−(1+ρ)^{−ζ})
- a_cp (io_matrix.csv); cap0_ui (capacities.csv); site_i, sub_i, sh_j, pkm_l (locations.csv); pv_c, pe_c (p_imp, p_exp)
- wb_m = rlev·wmax_m/(|Q|θ), pw_mq = p_low+(p_high−p_low)((q−1)/(|Q|−1))^{expo} (mines.csv)
- pd_cit = (min(rc_c, p0_c+(rc_c−p0_c)(h−1)/(|T|−1)) if rc_c>0 else p0_c)(1−sub_i·energy_c)
- d_jt = dt(1+rse/100)sh_j(1+gd/100)^{θh}; μ(d) = rf+rv·d (d>0): f_ij (pm), fn_ik (symmetrized pp), fm_mi (mp), fv_j = μ(pkm_j), fe_i = μ(pkm_i)
- sb_ug = (0, 1, s3, s4)_g·hhat_u, ω_ugi = site_i·phihat_u·(0.5^{beta_u−1}−1, 1, s3, s4·pen4)_g

Variables
- z_pit, w_mqt, xm_mit, u_cit, vr_cit, xn_cikt (i≠k), x_cijt, v_cjt, e_cit, s_ugit ≥ 0; y_uit ∈ {0,1} (UE×TE)

Objective
- min Σ_t θδ_t [σ Σ_{TS,UE,g,i} ω_ugi s_ugiτ + Σ pd_cit u_cit + Σ pw_mq w_mqt + Σ f_ij x_cijt + Σ(fv_j+pv_c) v_cjt + Σ fm_mi xm_mit + Σ(fe_i−pe_c) e_cit + Σ fn_ik xn_cikt + Σ(fe_i+pv_c) vr_cit]

Constraints
- Σ_p a_cp z_pit + u_cit(CR) + [Σ_{c_m=c} xm_mit + vr_cit](CM) + Σ_{k≠i}(xn_ckit − xn_cikt)(CI) − [Σ_j x_cijt + e_cit](CF) ≥ 0 ∀ c, i, t
- Σ_q w_mqt − Σ_i xm_mit ≥ 0 ∀ m, t; Σ_t w_mqt ≤ wb_m ∀ m, q; Σ_{PI} z_pit ≤ iron ∀ i, t
- Σ_{u_p=u} b_p z_pit − Σ_{TS,g} sb_ug s_ugiτ(UE) ≤ cap0_ui ∀ u, i, t; Σ_g s_ugit − y_uit = 0 ∀ u∈UE, i, t∈TE
- Σ_i x_cijt + v_cjt ≥ d_jt ∀ c∈CF, j, t; Σ_{CF,i} e_cit ≤ eu ∀ t
