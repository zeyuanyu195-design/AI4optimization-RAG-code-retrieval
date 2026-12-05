Sets
- T = {1..nT}, F (flights), H (airports), S (scenarios); Fd_k, Fa_k ⊆ F: departing/arriving flights at k ∈ H
- E2: aircraft connections; E1 = E2 ∪ passenger_connections; D_k(φ): envelope segments q under φ ∈ {VMC, IMC}
- Bd_i = {Sd_i−δ+1..Sd_i+δ}, Ba_i = {Sa_i−δ+1..Sa_i+δ}; Td_i = {Sd_i−δ+1..Sd_i+δ+ld_i}, Ta_i = {Sd_i−δ+dm_i+1..Sa_i+δ+la_i}

Parameters
- nT, δ (instance.json); ρ (parameters.csv: rho); Sd_i, Sa_i, ds_i, dm_i, dx_i, ld_i, la_i, cd_i, ca_i (flights); g_it = |t−Sd_i|
- τ2_ij (E2), τ1_ij (max connection time on E1); p_s, φ_kts (scenarios); a_kq, b_kq, Q_kq(φ) (capacity_envelopes)
- Indicators = 1 before window, 0 after; Sum(z) = Σ_{t∈T} z_t including fixed leading 1s

Variables
- wd_it ∈ {0,1} (Bd_i), wa_it ∈ {0,1} (Ba_i) ∀ i ∈ F; xd_its ∈ {0,1} (Td_i), xa_its ∈ {0,1} (Ta_i), vd_is, va_is ≥ 0 ∀ i ∈ F, s ∈ S

Objective
- min ρ Σ_{i∈F, t∈Bd_i} g_it(wd_{i,t-1} − wd_it) + (1−ρ) Σ_{s∈S} p_s Σ_{i∈F}(cd_i vd_is + ca_i va_is)

Constraints
- Monotonicity: wd_it ≤ wd_{i,t-1}, wa_it ≤ wa_{i,t-1}, xd_its ≤ xd_{i,t-1,s}, xa_its ≤ xa_{i,t-1,s} on active windows
- First stage: Sum(wa_i) − Sum(wd_i) = ds_i ∀ i ∈ F; Sum(wd_j) − Sum(wa_i) ≥ τ1_ij ∀ (i,j) ∈ E1
- Recourse ∀ i ∈ F, s ∈ S: Sum(xd_is) − Sum(wd_i) = vd_is ≤ ld_i; Sum(xa_is) − Sum(wa_i) ≤ va_is ≤ la_i; dm_i ≤ Sum(xa_is) − Sum(xd_is) ≤ dx_i
- Turnaround & capacity: Sum(xd_js) − Sum(xa_is) ≥ τ2_ij ∀ (i,j) ∈ E2, s; a_kq Σ_{Fd_k}(xd_{i,t-1,s}−xd_its) + b_kq Σ_{Fa_k}(xa_{i,t-1,s}−xa_its) ≤ Q_kq(φ_kts) ∀ k, t, q, s
- Dominance ∀ i ∈ F, s ∈ S: xd_its ≥ wd_it (t ∈ Bd_i ∩ Td_i); xa_{i,t-ds_i+dm_i,s} ≥ wa_it (t ∈ Ba_i, t−ds_i+dm_i ∈ Ta_i)
