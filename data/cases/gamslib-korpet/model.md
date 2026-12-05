Sets
- T (periods.csv, h=1..|T|), TE (expand=1), TS = {(t,τ)∈T×TE : τ≤t}; I, J (locations.csv: kind=p, r)
- U (units.csv), G = {1..4}; P (processes.csv: unit u_p, util b_p, cost op_p)
- C (commodities.csv): roles CR, CB, CI, CFR, CFP, CF = CFR∪CFP, shippable CS (ship=1)
- B = {(f,b)∈blending.csv : b∈CB}; Q (quality_bounds.csv: f, q, sense, bnd, dyn)

Parameters
- yr, my0, y0, eu, imu, Y, ρ, s3, s4, pen4 (parameters.csv); my_t = my0+yr·h, δ_t = (1+ρ)^{y0−my_t}, σ = ρ/(1−(1+ρ)^{−Y})
- su_t (periods.csv); kat_ui = cap0_ui(1+exp_t1_i), site_i (capacities.csv, locations.csv); a_cp (io_matrix.csv)
- pv_c, pe_c, at_cq (commodities.csv); tc_id (transport_costs.csv); r_cjt = (tq0_c·share_pct_cj/100)(1+growth_c)^{my_t−y0}
- ss_ug = (0, 1, s3, s4)_g·size_u, ω_ugi = site_i·cost_u·(0.5^{scale_u−1}−1, 1, s3, s4·pen4)_g (units.csv)

Variables
- z_pit, vr_cit, w_bfit, xi_cikt (tc_ik>0), xf_cijt, vf_cjt, e_cit, s_ugit ≥ 0; y_uit ∈ {0,1} (TE)

Objective
- min Σ_t yr·δ_t [σ Σ_{TS,u,g,i} ω_ugi s_ugiτ + Σ pv_c vr_cit + Σ op_p z_pit + Σ tc_ij xf_cijt + Σ tc_ik xi_cikt + Σ pv_c vf_cjt − Σ pe_c e_cit]

Constraints
- Σ_p a_cp z_pit + vr_cit ≥ 0 ∀ c∈CR, i, t; Σ_p a_cp z_pit + Σ_{tc_ik>0}(xi_ckit − xi_cikt)(CS) − Σ_{(f,c)∈B} w_cfit(CB) ≥ 0 ∀ c∈CB∪CI, i, t
- Σ_{(f,b)∈B} w_bfit − Σ_j xf_fijt = 0 ∀ f∈CFR, i, t; Σ_p a_cp z_pit − Σ_j xf_cijt − e_cit ≥ 0 ∀ c∈CFP, i, t
- Σ_{(f,b)∈B} at_bq w_bfit {≥,≤} (su_t if dyn=1 else bnd)·Σ_j xf_fijt ∀ (f,q,sense,bnd,dyn)∈Q, i, t
- Σ_{u_p=u} b_p z_pit − Σ_{TS,g} ss_ug s_ugiτ ≤ kat_ui ∀ u, i, t; Σ_g s_ugit − y_uit = 0 ∀ u, i, t∈TE
- Σ_i xf_cijt + vf_cjt(CFP) ≥ r_cjt ∀ c∈CF, j, t; Σ_{CFP,i} e_cit ≤ eu ∀ t; Σ_{CFP,j} vf_cjt ≤ imu ∀ t
