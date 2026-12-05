Sets
- N: network nodes (data/nodes.csv: node), with supply subset N_S = {n ∈ N : b_n < 0} and demand subset N_D = {n ∈ N : b_n > 0}
- A ⊆ N × N: directed arcs (data/arcs.csv: start_node, end_node)

Parameters
- b_n: signed flow imbalance at node n (data/nodes.csv: supply_demand)
- c_ij: unit traversal cost on arc (i,j) (data/arcs.csv: cost)
- a_ij ∈ {0,1}: 1 if arc (i,j) is attackable (data/arcs.csv: attackable)
- K: maximum number of arcs that may be attacked (data/parameters.csv: attack_budget)
- M = |N| · max_{(i,j)∈A} c_ij: derived per-unit penalty on unsatisfied supply or demand; interdicting an attackable arc adds surcharge 2M + 1

Variables
- ρ_n ∈ ℝ, continuous (free): dual potential of flow balance at node n, ∀ n ∈ N
- x_ij ∈ {0,1}, binary: 1 if arc (i,j) is interdicted, ∀ (i,j) ∈ A

Objective
- max Σ_{n∈N} b_n · ρ_n

Constraints
- Dual arc feasibility: ρ_j − ρ_i − (2M + 1) · a_ij · x_ij ≤ c_ij, ∀ (i,j) ∈ A
- Unsatisfied supply dual bound: −ρ_n ≤ M, ∀ n ∈ N_S
- Unsatisfied demand dual bound: ρ_n ≤ M, ∀ n ∈ N_D
- Interdiction budget: Σ_{(i,j)∈A} x_ij ≤ K
