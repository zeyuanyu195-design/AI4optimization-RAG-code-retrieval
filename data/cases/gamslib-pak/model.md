Sets
- TE = (t_0, t_1, …, t_nT): ordered extended planning years (data/periods.csv: period), with base year t_0, planning years T = (t_1, …, t_nT) (index k = 1, …, nT), and terminal year t_nT
- J: sectors (data/sectors.csv: sector), partitioned into J_tr = {j ∈ J : is_traded = 1} and J_nt = {j ∈ J : is_traded = 0}

Parameters
- sb, tib, mb, eb, gnpb, cb, ρ = rho, r, g, γ = gama, d, α = alpha, mgnp, mi, p, β = beta, ee, q, num (data/parameters.csv)
- κ_j: capital-output ratio of sector j (data/sectors.csv: capital_output_ratio)
- vb_j = gnpb if j ∈ J_nt else 0; ib_j = tib if j ∈ J_nt else 0
- e_k = eb · (1 + ee)^k, δ_k = (1 + ρ)^{−k} for k = 1, …, nT
- dis = (1 + r)^{−nT} (1 − α)(1 + g) / (r − g)

Variables
- v_{k,j} ≥ 0: net output of sector j in planning year t_k, ∀ k ∈ {1,…,nT}, j ∈ J
- i_{q,j} ≥ 0 (fixed i_{0,j} = ib_j at q = 0): investment in sector j in year t_q, ∀ q ∈ {0,…,nT}, j ∈ J
- ks_{q,j} free (fixed ks_{0,j} = 0 at q = 0): capital stock of sector j in year t_q, ∀ q ∈ {0,…,nT}, j ∈ J
- s_k ≥ 0: gross domestic savings in year t_k, ∀ k ∈ {1,…,nT}
- gnp_k, m_k free: GNP and traditional imports in year t_k, ∀ k ∈ {1,…,nT}
- f_k free (with upper bound f_k ≤ 0 when nT − k < num): net foreign capital inflow in year t_k, ∀ k ∈ {1,…,nT}
- ti_q free: total investment in year t_q, ∀ q ∈ {0,…,nT}
- c_q free (fixed c_0 = cb at q = 0): consumption in year t_q, ∀ q ∈ {0,…,nT}
- fb free: total discounted foreign aid

Objective
- max Σ_{k=1}^{nT} δ_k c_k − γ · fb + d · dis · gnp_{nT}

Constraints
- GNP & investment definitions: gnp_k − Σ_{j∈J} v_{k,j} = 0, ti_k − s_k − f_k = 0, ∀ k ∈ {1,…,nT}; ti_q − Σ_{j∈J} i_{q,j} = 0, ∀ q ∈ {0,…,nT}
- Trade gap & national income: f_k − m_k + Σ_{j∈J_tr} v_{k,j} = −e_k, gnp_k − c_k − ti_k + f_k = 0, ∀ k ∈ {1,…,nT}
- Capacity & capital accumulation: v_{k,j} − (1/κ_j) ks_{k,j} ≤ vb_j, ∀ k ∈ {1,…,nT}, j ∈ J; ks_{q+1,j} − ks_{q,j} − i_{q,j} = 0, ∀ q ∈ {0,…,nT−1}, j ∈ J
- Savings & import bounds: s_k − α · gnp_k ≤ sb − α · gnpb, m_k − mgnp · gnp_k − mi · ti_k ≥ mb − mgnp · gnpb − mi · tib, ∀ k ∈ {1,…,nT}
- Investment & consumption growth: ti_{q+1} − (1 + β) ti_q ≤ 0, ti_{q+1} − ti_q ≥ 0, c_{q+1} − (1 + p) c_q ≥ 0, ∀ q ∈ {0,…,nT−1}
- Foreign inflow cap & total aid: f_k − q · gnp_k ≤ 0, ∀ k ∈ {1,…,nT}; fb − Σ_{k=1}^{nT} δ_k f_k = 0
