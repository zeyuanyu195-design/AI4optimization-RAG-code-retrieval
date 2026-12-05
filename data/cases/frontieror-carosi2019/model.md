Sets
- D: directions d (directions[].pattern_id); T = ⋃_{d∈D} T_d: trips (potential_trips), initial/final subsets T_d^{ini}, T_d^{fin}
- G_d^{TT} = (N_d^{TT}, A_d^{TT}): timetable graph per d, N_d^{TT} = T_d ∪ {O_d^-, O_d^+}, backward star B(i) = {(u,i) ∈ A_d^{TT}}
- G^{VS} = (N^{VS}, A^{VS}): vehicle circulation graph, N^{VS} = {O^-, O^+} ∪ {i^-, i^+ : i ∈ T}

Parameters
- α (objective_function.alpha); M, K, β, s_m (parameters.csv: vehicle_cost_M, default_max_fleet, outline_wait_buffer_minutes, minutes_per_hour)
- st_i, et_i, a_i, sn_i, en_i, h_i: start/end/main-stop times, terminals, window of trip i ∈ T
- l̂_h, lmin_h, lmax_h: ideal/min/max headways in minutes (time_windows seconds / s_m)
- δmin_{n,h}, δmax_{n,h}: dwell bounds (stopping_times); t^+_{n,h}, t^-_{n,h}: depot pull-out/in times (pull_in_out_times)
- A_d^{TT} costs c^d_{uv}: 0 on (O_d^-, i) (i ∈ T_d^{ini}) and (i, O_d^+) (i ∈ T_d^{fin}); (a_j − a_i − l̂_{h_i})^2 on (i,j) with lmin_{h_i} ≤ a_j − a_i ≤ lmax_{h_i}; supply b^d_n = −1 (O_d^-), +1 (O_d^+), 0 (T_d)
- A^{VS} (cost c_{uv}, cap u_{uv}): (i^-,i^+) (0, 1); (O^-,i^-) (t^+_{sn_i,h_i}, 1); (i^+,O^+) (t^-_{en_i,h_i}, 1); (O^+,O^-) (M, K); inter-trip (i^+,j^-) with 0 ≤ w_{ij} = st_j − et_i ≤ max(δmax_{en_i,h_i}, t^-_{en_i,h_i} + δmin_{O,h_i} + β): in-line (en_i = sn_j, δmin_{en_i,h_i} ≤ w_{ij} ≤ δmax_{en_i,h_i}) → (w_{ij} − δmin_{en_i,h_i}, 1); out-line (en_i ≠ sn_j, w_{ij} ≥ t^-_{en_i,h_i} + δmin_{O,h_i} + t^+_{sn_j,h_j}) → (t^-_{en_i,h_i} + t^+_{sn_j,h_j}, 1)

Variables
- y^d_{uv} ∈ {0,1} ∀ d ∈ D, (u,v) ∈ A_d^{TT}; 0 ≤ x_{uv} ≤ u_{uv} continuous ∀ (u,v) ∈ A^{VS}

Objective
- min α Σ_{(u,v)∈A^{VS}} c_{uv} x_{uv} + Σ_{d∈D} Σ_{(u,v)∈A_d^{TT}} c^d_{uv} y^d_{uv}

Constraints
- Timetable path: Σ_{(u,n)∈A_d^{TT}} y^d_{un} − Σ_{(n,v)∈A_d^{TT}} y^d_{nv} = b^d_n, ∀ d ∈ D, n ∈ N_d^{TT}
- Vehicle circulation: Σ_{(u,n)∈A^{VS}} x_{un} − Σ_{(n,v)∈A^{VS}} x_{nv} = 0, ∀ n ∈ N^{VS}
- Trip linking: Σ_{(u,i)∈B(i)} y^{d(i)}_{ui} − x_{i^-,i^+} = 0, ∀ i ∈ T
