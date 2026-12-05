Sets
- TP = (t_0,…,t_K) ordered periods (periods.csv: period): settlement 0, payment indices T = {1,…,K} (p = k−1), maturity K
- I ordered tranches (tranches.csv: tranche, j = predecessor of i): N (is_normal=1), M (is_normal=0)

Parameters
- cg, nom, s, psa, d, minn, minm, ry, mmo, mpy, b0, rmp, sh_hi, sh_lo (parameters.csv)
- cp0_i, yl0_i, wlo0_i, wup0_i (tranches.csv: coupon, yield, low_wal, up_wal)
- rt(u) = (1 + u/mpy)^{mpy/d} − 1: cd = rt(cg), sd = rt(s), yr = rt(ry), cp_i = rt(cp0_i), yl_i = rt(yl0_i), cmax = max_i cp_i
- wlo_i = d·wlo0_i, wup_i = d·wup0_i (i ∈ N); age = (mmo − K·mpy/d)/mpy; b_k = b0(psa/100)min((k+age·d)/(d·rmp), 1) (k ∈ T)
- a = nom·cd/(1−(1+cd)^{−K}); po_k = nom(1−(1+cd)^{k−K})/(1−(1+cd)^{−K}) (0 ≤ k ≤ K)
- bv_K = 0, bv_k = (bv_{k+1} + a − sd·po_k)/(1+cmax) (k < K); bvf_k = 1 if k=K or po_k=0 else min(bv_k/po_k, 1)
- pe_0 = nom, pe_k = pe_p(1−b_k)^{1/d}po_k/po_p; cf_k = (1+cd−sd)pe_p − pe_k; pr_k = pe_p·bvf_p − pe_k·bvf_k (k ∈ T)
- Sp = Σ_T pr_k, B = sh_hi·Sp, S = sh_lo·Sp; walp_0 = 0, walp_k = (Σ_{q≤k} q·pr_q)/(Σ_{q≤k} pr_q) (k ∈ T)
- ZP = {(i,k) : i ∈ M or walp_k ≤ wup_i}; ZPT = {(i,k) ∈ ZP : k ∈ T}

Variables
- x_ik ≥ 0 (I×{0,…,K}), fixed x_ik = 0 if k = K or (k ∈ T and (i,k+1) ∉ ZP)
- p_ik ≥ 0 (i ∈ N, (i,k) ∈ ZPT), p_mk free (M×T); c_ik ≥ 0 (ZPT); r_k ≥ 0 (T); y_ik ≥ 0 (I×T); z_ik ∈ {0,1} (ZPT); tin_i ∈ {0,1} (I)

Objective
- max Σ_{(i,k)∈ZPT} (1+yl_i)^{−k} c_ik + Σ_{k∈T} (1+yr)^{−k} r_k

Constraints
- p_ik = x_ip − x_ik, c_ik = cp_i x_ip + p_ik ∀ (i,k) ∈ ZPT
- Σ_{n:(n,k)∈ZPT} p_nk − Σ_M (cp_m x_mp − c_mk) = pr_k, Σ_{i:(i,k)∈ZPT} c_ik + r_k = cf_k ∀ k ∈ T
- p_nk ≤ cf_k z_nk ∀ n ∈ N, (n,k) ∈ ZPT; c_mk ≤ cf_k z_mk, p_mk ≤ pr_k z_mk ∀ m ∈ M, k ∈ T; z_mk = 1 if ¬∃ n ∈ N : (n,k) ∈ ZP
- wlo_n x_n0 ≤ Σ_{k:(n,k)∈ZPT} k·p_nk ≤ wup_n x_n0 ∀ n ∈ N
- Σ_{i:(i,k)∈ZPT} z_ik = 1 ∀ k ∈ T; y_ik − y_{i,k+1} ≥ 0 (k<K; y_iK ≥ 0), y_ik = y_jk + z_ik (no y_jk on first i) ∀ (i,k) ∈ ZPT
- S·tin_i ≤ x_i0 ≤ B·tin_i ∀ i ∈ I; Σ_N tin_n ≥ minn; Σ_M tin_m ≥ minm
