Sets
- T = {t_1, ..., t_H} (years.csv: year); L (lands.csv: land)
- K = {k_1, ..., k_M} (ages.csv: age): yearling k_1, dairy ages K_D = {k : is_dairy_cow = 1} (starting at k_2), sale age k_M

Parameters
- A_l, y_l (lands.csv: gr_area, gr_yield); n0_k (ages.csv: initial_count)
- parameters.csv: y_S (sb_yield); H_0, A_tot, W_0 (housing_cap, land_cap, labor_cap); g_in, s_in (gr_intake, sb_intake); a_H (hf_land); w_H, w_C, w_G, w_S (hf_labor, cow_labor, gr_labor, sb_labor); δ_H, δ_C (hf_decay, cow_decay); β (birthrate); N_min, N_max (min_final_cows, max_final_cows); p_B, p_H, p_C, p_M, p_G, p_S (bl_price, hf_price, cow_price, milk_price, gr_price, sb_price); c_G, c_S, c_O, C_R, c_H, c_C, c_GL, c_SL (gr_cost, sb_cost, overtime_cost, regular_time_cost, hf_cost, cow_cost, gr_land_cost, sb_land_cost); ι, N_L (installment, loan_term)
- m_t = N_L − (t_H − t + 1); r_D = p_B·β/2 + p_M − c_C

Variables (all ≥ 0, continuous)
- s_t, gb_t, gs_t, bb_t, bs_t, nb_t, hs_t, ot_t, u_t, π_t ∀ t ∈ T; g_tl ∀ t ∈ T, l ∈ L; x_tk ∀ t ∈ T, k ∈ K

Objective
- max Σ_{t∈T} (π_t − ι · m_t · u_t)

Constraints
- x_{t_1,k} = n0_k ∀ k ∈ K; N_min ≤ Σ_{k∈K_D} x_{t_H,k} ≤ N_max
- nb_t + x_{t,k_1} + Σ_{k∈K_D} x_tk − Σ_{d≤t} u_d ≤ H_0, ∀ t ∈ T
- Σ_{k∈K_D} g_in x_tk ≤ gb_t − gs_t + Σ_{l∈L} g_tl and Σ_{k∈K_D} s_in x_tk ≤ bb_t − bs_t + s_t, ∀ t ∈ T
- g_tl ≤ y_l A_l ∀ t, l; s_t/y_S + a_H(nb_t + x_{t,k_1}) + Σ_{l∈L} g_tl/y_l + Σ_{k∈K_D} x_tk ≤ A_tot ∀ t ∈ T
- w_H(nb_t + x_{t,k_1}) + Σ_{k∈K_D} w_C x_tk + Σ_{l∈L} (w_G/y_l) g_tl + (w_S/y_S) s_t − ot_t ≤ W_0, ∀ t ∈ T
- nb_t + hs_t = Σ_{k∈K_D} (β/2) x_tk ∀ t ∈ T; for t > t_1: x_{t,k_1} = (1−δ_H) nb_{t−1}, x_{t,k_2} = (1−δ_H) x_{t−1,k_1}, x_{t,k+1} = (1−δ_C) x_{t−1,k} ∀ k ∈ K_D
- π_t = Σ_{k∈K_D} r_D x_tk + p_H hs_t + p_C x_{t,k_M} + p_G gs_t + p_S bs_t − c_G gb_t − c_S bb_t − c_O ot_t − C_R − c_H(nb_t + x_{t,k_1}) − Σ_{l∈L} (c_GL/y_l) g_tl − (c_SL/y_S) s_t − ι Σ_{d≤t} u_d, ∀ t ∈ T
