Sets
- N: farms incl. depot 0 (data/farms.csv: farm); F_d ⊆ N: depot and daily farms; F_a ⊆ N: alternate farms (farms.csv: frequency)
- E = {(i, j) ∈ N × N : i < j}: undirected links; K = {1, …, num_day_types}: day types (parameters.csv)

Parameters
- (X_i, Y_i): coordinates (farms.csv: x_coord, y_coord); d_ij = √((X_i − X_j)² + (Y_i − Y_j)²)
- q_i: collection per visit (farms.csv: collection); Q: tanker capacity (parameters.csv: tanker_capacity)
- (a, κ): alternate farm fixed to day type κ (parameters.csv: anchor_farm, anchor_day_type)
- B = |N| − 1: flow bound

Variables
- x_ijk ∈ {0, 1}: link (i, j) used on day type k, ∀ (i, j) ∈ E, k ∈ K
- y_ik ∈ {0, 1}: alternate farm i visited on day type k, ∀ i ∈ F_a, k ∈ K; y_aκ = 1
- f_ijk, f_jik ≥ 0: connectivity flow sent from the depot along link (i, j) in each direction

Objective
- min Σ_{k∈K} Σ_{(i,j)∈E} d_ij · x_ijk

Constraints
- Degree, daily: Σ_{e∈E: i∈e} x_ek = 2, ∀ i ∈ F_d, k ∈ K
- Degree, alternate: Σ_{e∈E: i∈e} x_ek = 2·y_ik, ∀ i ∈ F_a, k ∈ K
- Tanker: Σ_{i∈F_a} q_i · y_ik ≤ Q − Σ_{i∈F_d} q_i, ∀ k ∈ K
- Alternate farms once: Σ_{k∈K} y_ik = 1, ∀ i ∈ F_a
- Link capacity: f_ijk + f_jik ≤ B · x_ijk, ∀ (i, j) ∈ E, k ∈ K
- Connectivity (sub-tour elimination): Σ_j f_jik − Σ_j f_ijk = 1, ∀ i ∈ F_d ∖ {0}, k ∈ K; = y_ik, ∀ i ∈ F_a, k ∈ K
