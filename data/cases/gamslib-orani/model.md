Sets
- C (commodities.csv: commodity), I (industries.csv: industry), S = {D, M} = {domestic, imported} (demands.csv: source)

Parameters
- γ_c (commodities.csv); wl_i, L_i, K_i (industries.csv); fam_cs, exp_cs, dty_cs, ε_cs (demands.csv); io_csi (io_flows.csv); Q_ci (outputs.csv); fx (exogenous.csv); θ, pc_max (parameters.csv)
- amt_i = Σ_{c,s} io_csi + L_i + K_i; tot_cs = Σ_i io_csi + fam_cs + exp_cs + dty_cs; net_cs = tot_cs − dty_cs
- α_csi = io_csi / Σ_{s'} io_{cs'i}; αk_i = K_i / (L_i + K_i); αe_cs = fam_cs / Σ_{s'} fam_{cs'}; sb_cs = fam_cs / Σ_{c',s'} fam_{c's'}
- η_{cs,c's'} = −ε_cs sb_{c's'} + I(c=c')(αe_{c's'} − I(s=s')); elev = Σ_{c,s} exp_cs; mlev = Σ_c tot_cM
- m_ci = Q_ci / Σ_{i'} Q_{ci'}; r_ci = Q_ci / Σ_{c'} Q_{c'i}; nm_c = tot_cM / mlev; nx_c = exp_cD / Σ_{c'} exp_{c'D}

Variables
- Free continuous (fixed to fx where listed): b, cr, et, l, mt, pc, phi, w, ws, ye; df_c, e_c, px_c, pm_c, t_c, v_c; k_i, kappa_i, li_i, pk_i, z_i; cn_cs, p_cs; q_ci; x_csi

Objective
- min pc

Constraints
- cn_cs − ε_cs ye − Σ_{c',s'} η_{cs,c's'} p_{c's'} = 0 ∀ c, s; px_c + γ_c e_c − df_c = 0 ∀ c
- q_ci − z_i + Σ_{c'} (r_{c'i} − I(c'=c)) p_{c'D} = 0 ∀ c, i; x_csi − z_i + Σ_{s'} (I(s'=s) − α_{cs'i}) p_{cs'} = 0 ∀ c, s, i
- k_i − z_i + (1 − αk_i)(pk_i − w) = 0, li_i − z_i + αk_i(w − pk_i) = 0, k_i − kappa_i = 0 ∀ i
- Σ_{c,s} (I(s=D) r_ci − io_csi/amt_i) p_cs − (K_i/amt_i) pk_i − (L_i/amt_i) w = 0 ∀ i
- p_cD − px_c − v_c − phi = 0, p_cM − pm_c − t_c − phi = 0 ∀ c
- Σ_i m_ci q_ci − Σ_i (io_cDi/net_cD) x_cDi − (fam_cD/net_cD) cn_cD − (exp_cD/tot_cD) e_c = 0 ∀ c; Σ_i wl_i li_i − l = 0
- mt − Σ_c nm_c(pm_c + Σ_i (io_cMi/net_cM) x_cMi + (fam_cM/net_cM) cn_cM) = 0; et − Σ_c nx_c(px_c + e_c) = 0; b − (elev·et − mlev·mt)/100 = 0
- pc − Σ_{c,s} sb_cs p_cs = 0; w − θ·pc − ws = 0; cr − ye + pc = 0; pc ≤ pc_max
