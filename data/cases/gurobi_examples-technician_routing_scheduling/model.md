Sets
- K: technicians (technicians.csv); C: customers (customers.csv); L: towns (travel_times.csv, depots, customer towns); D ⊆ L: depots
- Q_c ⊆ K: technicians qualified for c's job type (qualifications.csv)

Parameters
- cap_k, o_k: capacity and depot (technicians.csv: capacity_min, depot)
- ℓ_c: town of c; a_c, b_c: window start/end; e_c: due time (customers.csv)
- d_c, π_c: duration and priority of c's job type (job_types.csv)
- τ_ij: travel time, symmetric, τ_ii = 0 (travel_times.csv)
- H, P, φ: horizon, unfilled penalty, window penalty fraction (parameters.csv)
- M_ij = H + d_i + τ_{ℓi,ℓj}; M'_oj = H + τ_{o,ℓj}

Variables
- x_ck ∈ {0,1}: c served by k; g_c ∈ {0,1}: c unfilled; u_k ∈ {0,1}: k used
- y_ijk ∈ {0,1}: k drives i→j, ∀ i,j ∈ L; y_ijk = 0 if i or j ∈ D∖{o_k}
- 0 ≤ t_l ≤ H: service start in town l; z_c, α_c, β_c ≥ 0: lateness, early/late window deviation

Objective
- min Σ_{c∈C} π_c·(z_c + φ·P·(α_c + β_c) + P·g_c)

Constraints
- Σ_{k∈Q_c} x_ck + g_c = 1, Σ_{k∈K} x_ck ≤ 1, ∀ c
- Σ_c d_c x_ck + Σ_{i,j∈L} τ_ij y_ijk ≤ cap_k u_k, ∀ k
- Σ_{i∈L} y_{i,ℓc,k} = x_ck, Σ_{j∈L} y_{ℓc,j,k} = x_ck, ∀ k, c
- Σ_{c∈C} y_{ℓc,o_k,k} = u_k, Σ_{c∈C} y_{o_k,ℓc,k} = u_k, ∀ k
- t_{ℓj} ≥ t_{ℓi} + d_i + τ_{ℓi,ℓj} − M_ij (1 − Σ_k y_{ℓi,ℓj,k}), ∀ i, j ∈ C
- t_{ℓj} ≥ t_o + τ_{o,ℓj} − M'_oj (1 − Σ_k y_{o,ℓj,k}), ∀ o ∈ D, j ∈ C
- t_{ℓc} + α_c ≥ a_c, t_{ℓc} − β_c ≤ b_c, z_c ≥ t_{ℓc} + d_c − e_c, ∀ c
