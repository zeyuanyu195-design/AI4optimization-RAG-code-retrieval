Sets
- R: resources = stations ∪ tracks (stations.csv: id, tracks.csv: id)
- K: trains (trains.csv: id); path_k = (r_k1, …, r_kn): the train's route (routes.csv: resources) from its start resource (trains.csv: start) to the end
- next_k(r): resource after r on path_k, or "exit" for the last one; t_{k,exit} ≡ tf_k
- K_r = {k : r ∈ path_k}: trains using resource r; pairs (i,j) ∈ K_r with i before j in file order

Parameters
- d_r: occupation time of resource r (duration); c_r: capacity of r (capacity)
- M = |K| · Σ_{r∈R} d_r: big-M constant
- D_k = Σ_{r∈path_k} d_r: minimum running time of train k

Variables
- t_kr ≥ 0, ∀ k∈K, r∈path_k: entry time of train k into r; t_{k,r_k1} = 0 (fixed)
- tf_k ≥ 0: exit time of train k from the network
- y_rij, y_rji ∈ {0,1}: i leaves r before j enters / j leaves r before i enters, ∀ r∈R, (i,j) ∈ K_r
- x_rij ∈ {0,1}: i and j overlap on r; x_rij = 0 if c_r = 1 and |K_r| > c_r

Objective
- min Σ_{k∈K} (tf_k − D_k)

Constraints
- Running time: t_{k,next_k(r)} − t_kr ≥ d_r, ∀ k∈K, r∈path_k not last
- Exit: tf_k − t_{k,r_kn} = d_{r_kn}, ∀ k∈K
- With u = next_i(r), v = next_j(r), ∀ r∈R, (i,j) ∈ K_r:
  - t_jr − t_iu ≥ −M (1 − y_rij);  t_ir − t_jv ≥ −M (1 − y_rji)
  - t_jv − t_ir ≥ −M (1 − x_rij);  t_iu − t_jr ≥ −M (1 − x_rij)
  - y_rij + y_rji + x_rij = 1
- Capacity (hotspot): Σ_{(i,j) ⊆ S, i before j} x_rij ≤ (c_r+1)c_r/2 − 1, ∀ r∈R with c_r > 1 and |K_r| > c_r, ∀ S ⊆ K_r with |S| = c_r + 1
