Sets
- I: all ammonia and fertilizer supply sources (data/sources.csv: source)
- ID ⊆ I: candidate domestic plant sites where is_domestic = 1 (data/sources.csv: source, is_domestic)
- K: regional demand centers (data/demand_centers.csv: demand_center)

Parameters
- fc^A_i: fixed erection cost of an ammonia plant at domestic site i ∈ ID (data/fixed_costs.csv: ammonia_fixed_cost)
- fc^F_j: fixed erection cost of a fertilizer plant at domestic site j ∈ ID (data/fixed_costs.csv: fertilizer_fixed_cost)
- c_{i,j}: unit production and shipping cost of ammonia from source i ∈ I to domestic site j ∈ ID (data/ammonia_costs.csv: unit_cost)
- d_{j,k}: unit production and shipping cost of fertilizer from source j ∈ I to demand center k ∈ K (data/fertilizer_costs.csv: unit_cost)
- r_k: required fertilizer demand at demand center k ∈ K (data/demand_centers.csv: demand)
- M = Σ_{k∈K} r_k: aggregate fertilizer demand used as uncapacitated plant big-M bound

Variables
- x_{i,j} ≥ 0, continuous: ammonia shipped from source i ∈ I to domestic site j ∈ ID, ∀ i ∈ I, j ∈ ID
- y_{j,k} ≥ 0, continuous: finished fertilizer shipped from source j ∈ I to demand center k ∈ K, ∀ j ∈ I, k ∈ K
- w_i ∈ {0, 1}, binary: 1 if an ammonia plant is erected at domestic site i ∈ ID, ∀ i ∈ ID
- z_j ∈ {0, 1}, binary: 1 if a fertilizer plant is erected at domestic site j ∈ ID, ∀ j ∈ ID

Objective
- min Σ_{i∈ID} fc^A_i · w_i + Σ_{j∈ID} fc^F_j · z_j + Σ_{i∈I} Σ_{j∈ID} c_{i,j} · x_{i,j} + Σ_{j∈I} Σ_{k∈K} d_{j,k} · y_{j,k}

Constraints
- Ammonia balance at domestic sites (ab): Σ_{i∈I} x_{i,j} − Σ_{k∈K} y_{j,k} ≥ 0, ∀ j ∈ ID
- Final fertilizer demand satisfaction (fd): Σ_{j∈I} y_{j,k} ≥ r_k, ∀ k ∈ K
- Ammonia plant erection limit (ia): M · w_i − Σ_{j∈ID} x_{i,j} ≥ 0, ∀ i ∈ ID
- Fertilizer plant erection limit (ifu): M · z_j − Σ_{k∈K} y_{j,k} ≥ 0, ∀ j ∈ ID
