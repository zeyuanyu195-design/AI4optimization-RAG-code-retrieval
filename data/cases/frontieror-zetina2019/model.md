Sets
- N = {0..n-1}: network nodes (instance.json: num_nodes)
- A ⊂ N×N: candidate directed arcs (i,j) (instance.json: arcs)
- K = {0..|K|-1}: commodities (instance.json: num_commodities, commodities)

Parameters
- f_ij: fixed installation cost of arc (i,j) ∈ A (fixed_costs["i_j"])
- c_ij^k: unit routing cost of commodity k ∈ K on arc (i,j) ∈ A (variable_costs["i_j"][k])
- o_k, d_k, W^k: origin node, destination node, and demand of commodity k ∈ K (commodities[k])
- b_i^k = -1 if i = o_k, +1 if i = d_k, and 0 otherwise, ∀ i ∈ N, k ∈ K

Variables
- y_ij ∈ {0,1}: 1 if arc (i,j) ∈ A is installed, ∀ (i,j) ∈ A
- x_ij^k ≥ 0, continuous: fraction of commodity k demand routed on arc (i,j), ∀ k ∈ K, (i,j) ∈ A

Objective
- min Σ_{(i,j)∈A} f_ij·y_ij + Σ_{k∈K} Σ_{(i,j)∈A} W^k·c_ij^k·x_ij^k

Constraints
- Flow conservation: Σ_{(j,i)∈A} x_ji^k - Σ_{(i,j)∈A} x_ij^k = b_i^k, ∀ k ∈ K, i ∈ N
- Disaggregated arc opening: x_ij^k - y_ij ≤ 0, ∀ k ∈ K, (i,j) ∈ A
