Sets
- V = {1..n}: tasks (instance.json: num_tasks); K = {1..m}: ordered stations (num_stations)
- E ⊂ V×V: precedence arcs (precedence_relations); F_i, P_i and F_i*, P_i*: direct and transitive successors/predecessors of i
- FS_i = {E_i..L_i}: assignable stations for i; FT_k = {i ∈ V : k ∈ FS_i}: candidate tasks at station k
- A_i = {j ≠ i : FS_i ∩ FS_j = ∅}: tasks incompatible with i on a station
- F_i^F = V \ ((F_i* \ F_i) ∪ P_i* ∪ A_i ∪ {i}), P_j^F = {i : j ∈ F_i^F}: forward followers/predecessors
- F_i^B = V \ (F_i* ∪ A_i), P_j^B = {i : j ∈ F_i^B}: backward wraparound followers/predecessors

Parameters
- t_i: processing time of task i (processing_times[i-1])
- τ_ij, μ_ij: forward and backward setup times (forward_setup_times[i-1][j-1], backward_setup_times[i-1][j-1])
- c_lo = ceil(Σ_{i∈V} t_i / m); c_hi = max(cycle_time, Σ_{i∈V} t_i + (n - 1)·max_{i,j} τ_ij + max_{i,j} μ_ij)
- E_i = max(1, ceil((t_i + Σ_{j∈P_i*} t_j) / c_hi)), L_i = min(m, m + 1 - ceil((t_i + Σ_{j∈F_i*} t_j) / c_hi))
- M_ij = n - |F_i*| - |P_j*|: rank big-M for j ∈ F_i^F

Variables
- x_ik ∈ {0,1}: 1 if task i assigned to station k, ∀ i ∈ V, k ∈ FS_i
- E_i ≤ z_i ≤ L_i, integer: station index of task i, ∀ i ∈ V
- |P_i*| + 1 ≤ r_i ≤ n - |F_i*|, integer: global sequence rank of task i, ∀ i ∈ V
- g_ijk ∈ {0,1}: 1 if j immediately follows i on station k, ∀ k ∈ K, i ∈ FT_k, j ∈ FT_k ∩ F_i^F
- h_ijk ∈ {0,1}: 1 if i is last and j is first on station k, ∀ k ∈ K, i ∈ FT_k, j ∈ FT_k ∩ F_i^B
- c_lo ≤ c ≤ c_hi, continuous: line cycle time

Objective
- min c

Constraints
- Assignment and station index: Σ_{k∈FS_i} x_ik = 1 and Σ_{k∈FS_i} k·x_ik - z_i = 0, ∀ i ∈ V
- Sequence out-degree: Σ_{j∈FT_k∩F_i^F} g_ijk + Σ_{j∈FT_k∩F_i^B} h_ijk - x_ik = 0, ∀ i ∈ V, k ∈ FS_i
- Sequence in-degree: Σ_{i∈FT_k∩P_j^F} g_ijk + Σ_{i∈FT_k∩P_j^B} h_ijk - x_jk = 0, ∀ j ∈ V, k ∈ FS_j
- Forward rank order: r_i - r_j + M_ij·Σ_{k∈FS_i∩FS_j} g_ijk ≤ M_ij - 1, ∀ i ∈ V, j ∈ F_i^F with FS_i ∩ FS_j ≠ ∅
- Precedence rank and station: r_i - r_j ≤ -1 and z_i - z_j ≤ 0, ∀ (i,j) ∈ E
- One wraparound arc per station: Σ_{i∈FT_k} Σ_{j∈FT_k∩F_i^B} h_ijk = 1, ∀ k ∈ K
- Station cycle load: Σ_{i∈FT_k} t_i·x_ik + Σ_{i∈FT_k} Σ_{j∈FT_k∩F_i^F} τ_ij·g_ijk + Σ_{i∈FT_k} Σ_{j∈FT_k∩F_i^B} μ_ij·h_ijk - c ≤ 0, ∀ k ∈ K
- Single-task self-loop: Σ_{i∈FT_k\{j}} x_ik + (n - m + 1)·h_jjk ≤ n - m + 1, ∀ k ∈ K, j ∈ FT_k ∩ F_j^B
- Non-empty stations: Σ_{i∈FT_k} x_ik ≥ 1, ∀ k ∈ K
