Sets
- TF (periods.csv: period, 1-based ord): T = {tf : is_operating=1} = (t_1,…,t_nT), TB = {tf : ∃ t ∈ T, ord(tf) < ord(t)}
- C (commodities.csv: commodity, by kind): CS (syncrude), CF (syncrude ∪ final), CRS (shale), CRR (rwater), CRG (gwater), CI (inter), CC (canyon), ER (emission)
- P (processes.csv: process), PMU (is_mining=1), PDU (is_ug_disp=1); M (units.csv: unit); I = {1,…,K} (K = nseg)

Parameters
- y0, θ = theta, ps, nutot, kbpd, days, hrs, baf, ems, caps, boxh, boxw, boxl, rfs, ρ = rho, ζ = zeta, lead, L = bflag, β = bfr, K = nseg (parameters.csv)
- Np_t (max_new_plants); p0_c, esc_c, lim_c, μ_c, bgc_c (commodities.csv); opc_p (op_cost); cs_m, ds_m (cost_share, daily_size); a_cp (io_matrix.csv); b_mp (unit_use.csv)
- Δ_t = (y0 + θ·ord(t)) − y0; δ_t = (1+ρ)^{−Δ_t}; pf_ct = p0_c(1+esc_c)^{Δ_t}; ncap_t = (kbpd·days/1000)Np_t
- nu_m = caps·nutot·cs_m/(ds_m·days); σ = (1+ρ)^{lead}ρ/(1−(1+ρ)^{−ζ}); ebm = ems/(boxh·boxw·boxl·hrs·days)
- w_c = baf·lim_c/K; f_ck = (p0_c/baf)[1 + (2k−1)(μ_c−1)/(2K)]; sr_ckt = f_ck(1+esc_c)^{Δ_t} (CRR)

Variables
- z_pt ≥ 0 (P×T); x_ct ≥ 0 (CF×T); us_ct ≥ 0 (CRS×T); h_m,tf ≥ 0 (M×TB); 0 ≤ uur_ckt ≤ w_c (CRR×I×T); 0 ≤ uug_ck ≤ w_c (CRG×I)

Objective
- max Σ_t θ·δ_t [Σ_{CF} pf_ct x_ct − Σ_{CRR,I} sr_ckt uur_ckt − Σ_p (opc_p + ps Σ_{CS} a_cp) z_pt − σ Σ_{m,tf: ord(tf)<ord(t)} nu_m h_m,tf] − Σ_{CRG,I} f_ck uug_ck

Constraints
- Σ_p a_cp z_pt + us_ct = 0 ∀ c ∈ CRS, t; Σ_p a_cp z_pt + Σ_k uur_ckt = 0 ∀ c ∈ CRR, t; Σ_{p,t} a_cp z_pt + Σ_k uug_ck = 0 ∀ c ∈ CRG
- Σ_p a_cp z_pt = 0 ∀ c ∈ CI, t; Σ_p a_cp z_pt − x_ct = 0 ∀ c ∈ CF, t
- Σ_{q≤L, PDU} z_{p,t_q} = 0; Σ_{L<q≤r, PDU} z_{p,t_q} − β Σ_{q≤r−L, PMU} z_{p,t_q} ≤ 0 ∀ r > L
- θ Σ_{p,t} a_cp z_pt ≤ lim_c ∀ c ∈ CC; θ Σ_t us_ct ≤ rfs·lim_c ∀ c ∈ CRS; ebm Σ_p a_cp z_pt ≤ lim_c − bgc_c ∀ c ∈ ER, t
- Σ_p b_mp z_pt − Σ_{tf: ord(tf)<ord(t)} h_m,tf ≤ 0 ∀ m, t; x_{c,t_r} − x_{c,t_{r−1}} ≤ ncap_{t_r} ∀ c ∈ CS, r (x_{c,t_0}=0)
