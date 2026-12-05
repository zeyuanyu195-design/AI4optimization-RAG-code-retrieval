Sets
- I = {1, …, n}: cities in file order (data/cities.csv: city)
- K = {1, …, k}: groups (k from parameters.csv: num_groups)
- Π = {(i,j) ∈ I × I : j ≤ i}: city pairs including i = j

Parameters
- q_i: population of city i in millions (cities.csv: population_millions)
- d_ij: rounded haversine distance in km (distances.csv: distance_km), d_ii = 0
- P = Σ_{i∈I} q_i / k: target group population (derived)
- Δ: maximum deviation from P (parameters.csv: max_population_deviation_millions)

Variables
- x_ik ∈ {0,1}: 1 if city i is in group k, ∀ i ∈ I, k ∈ K; x_11 fixed to 1
- z_ij ∈ {0,1}: 1 if cities i and j are in the same group, ∀ (i,j) ∈ Π
- −Δ ≤ e_k ≤ Δ, continuous: population deviation of group k, ∀ k ∈ K

Objective
- min Σ_{(i,j)∈Π} d_ij · z_ij

Constraints
- Assignment: Σ_{k∈K} x_ik = 1, ∀ i ∈ I
- Symmetry breaking: x_11 = 1
- Population balance: e_k = Σ_{i∈I} q_i · x_ik − P, ∀ k ∈ K
- Same-group link: z_ij ≥ x_ik + x_jk − 1, ∀ k ∈ K, (i,j) ∈ Π
