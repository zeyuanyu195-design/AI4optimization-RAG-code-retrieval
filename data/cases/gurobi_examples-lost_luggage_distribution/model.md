Sets
- N: locations (data/locations.csv: location); depot 0 (is_depot = 1); C = N ∖ {0}: customers
- A = {(i, j) ∈ N × N : i ≠ j}: arcs; K: vans 0, …, num_vans − 1 (parameters.csv)

Parameters
- (X_i, Y_i): coordinates (locations.csv: x_km, y_km); v: speed (parameters.csv: speed_km_per_hour)
- τ_ij = √((X_i − X_j)² + (Y_i − Y_j)²) / (v / 60): travel minutes
- T: max route minutes; W: van weight (parameters.csv: max_route_minutes, van_count_weight); n = |C|

Variables
- x_ijk ∈ {0, 1}: van k drives arc (i, j); y_ik ∈ {0, 1}: van k visits i; z_k ∈ {0, 1}: van k used
- 0 ≤ t_k ≤ T: route time of van k; s ≥ 0: longest route time
- 1 ≤ o_i ≤ n: visiting order of customer i (sub-tour elimination)

Objective
- min W · Σ_{k∈K} z_k + s

Constraints
- y_ik ≤ z_k, ∀ i ∈ C, k ∈ K
- t_k = Σ_{(i,j)∈A: j≠0} τ_ij · x_ijk, ∀ k ∈ K
- Σ_{k∈K} y_ik = 1, ∀ i ∈ C
- y_0k = z_k, ∀ k ∈ K
- Σ_{i:(i,j)∈A} x_ijk = y_jk and Σ_{i:(j,i)∈A} x_jik = y_jk, ∀ j ∈ N, k ∈ K
- Σ_{i∈N} y_{i,k−1} ≥ Σ_{i∈N} y_ik, ∀ k ∈ K, k ≥ 1
- t_k ≤ s, ∀ k ∈ K
- o_i − o_j + n · Σ_{k∈K} x_ijk ≤ n − 1, ∀ i, j ∈ C, i ≠ j
