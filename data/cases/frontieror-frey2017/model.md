Sets
- F = {0..nF−1} (flights), T = {0..nT−1} (periods), C = {0..nC−1} partitioned into C_r by type r ∈ R (carousels)
- K = {0..nK−1} (thresholds), M = {0..nM−1} with peak periods T_m = {start_m..end_m} (peak_intervals)
- W_ir = {Wmin_ir..Wmax_ir} (station bounds); S_i = {τ = (s_h, s_d) : S^{es}_i ≤ s_h ≤ S^{ls}_i, s_h ≤ s_d < S^e_i − Δ} after tightening S^{es}_i to the first positive arrival period (≤ S^{ls}_i)

Parameters
- Kcb_r, Kpp_r, Kws_r (carousel_types); Ks, dr, Δ (central_storage); wr (working_rate_bags_per_period)
- u^{ta}, u_k, p_k (objective); P_i, S^{es}_i, S^{ls}_i, S^e_i, A_{i,t} (flights, arrival_profile anchored at S^{es}_i)
- Φ_{i,t,τ}: end-of-period stored bags of flight i under τ (adding A_{i,t} for t < s_h, depleting up to dr/period for t ≥ s_d)
- Γ_{i,w,t,τ}: end-of-period belt bags of flight i on t ∈ [s_h, S^e_i−1] under w stations (loading up to w·wr/period) and τ

Variables
- x_{i,c,w,τ} ∈ {0,1} ∀ i ∈ F, r ∈ R, c ∈ C_r, w ∈ W_ir, τ ∈ S_i; y_{c,k,m} ∈ {0,1} ∀ c ∈ C, k ∈ K, m ∈ M; 0 ≤ z_{i,τ} ≤ 1 ∀ i ∈ F, τ ∈ S_i

Objective
- min Σ_{c∈C, k∈K, m∈M} p_k y_{c,k,m}

Constraints
- Assignment & z-link: Σ_{c,w,τ} x_{i,c,w,τ} = 1 ∀ i ∈ F; z_{i,τ} = Σ_{c,w} x_{i,c,w,τ} ∀ i ∈ F, τ ∈ S_i
- Station & parking caps (active periods): Σ_{i: S^{es}_i≤t<S^e_i} Σ_{w∈W_ir} Σ_{τ∈S_i: s_h≤t} w x_{i,c,w,τ} ≤ Kws_r and Σ P_i x_{i,c,w,τ} ≤ Kpp_r, ∀ r ∈ R, c ∈ C_r, t ∈ T
- Storage cap (active periods): Σ_{i∈F, τ∈S_i: Φ_{i,t,τ}>0} Φ_{i,t,τ} z_{i,τ} ≤ Ks, ∀ t ∈ T
- Peak utilization & single threshold: (1/Kcb_r) Σ_{i,w,τ} Γ_{i,w,t,τ} x_{i,c,w,τ} − Σ_{k∈K} u_k y_{c,k,m} ≤ u^{ta} ∀ r ∈ R, c ∈ C_r, m ∈ M, t ∈ T_m; Σ_{k∈K} y_{c,k,m} ≤ 1 ∀ c ∈ C, m ∈ M
