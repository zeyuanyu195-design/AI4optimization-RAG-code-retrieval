Sets
- N: network nodes (data/nodes.csv: node), with supply subset N_S = {n ∈ N : b_n < 0} and demand subset N_D = {n ∈ N : b_n > 0}
- A ⊆ N × N: directed arcs (data/arcs.csv: start_node, end_node), with capacitated subset A_C = {(i,j) ∈ A : u_ij ≥ 0}

Parameters
- b_n: signed flow imbalance at node n (data/nodes.csv: supply_demand)
- u_ij: flow capacity of arc (i,j), capacitated when u_ij ≥ 0 (data/arcs.csv: capacity)
- c_ij: unit shipping cost on arc (i,j) (data/arcs.csv: cost)
- a_ij ∈ {0,1}: 1 if arc (i,j) is attackable (data/arcs.csv: attackable)
- K: maximum number of arcs that may be attacked (data/parameters.csv: attack_budget)
- M = |N| · max_{(i,j)∈A} c_ij: derived per-unit penalty for unsatisfied supply or demand; interdicting an attackable arc adds surcharge 2M + 1

Variables
- ρ_n ∈ ℝ, continuous (free): dual potential of flow balance at node n, ∀ n ∈ N
- π_ij ≤ 0, continuous: dual price of capacity on arc (i,j), ∀ (i,j) ∈ A_C
- x_ij ∈ {0,1}, binary: 1 if arc (i,j) is interdicted, ∀ (i,j) ∈ A

Objective
- max Σ_{(i,j)∈A_C} u_ij · π_ij + Σ_{n∈N} b_n · ρ_n

Constraints
- Dual arc feasibility: ρ_j − ρ_i + π_ij · 𝕀[(i,j)∈A_C] − (2M + 1) · a_ij · x_ij ≤ c_ij, ∀ (i,j) ∈ A
- Unsatisfied supply dual bound: −ρ_n ≤ M, ∀ n ∈ N_S
- Unsatisfied demand dual bound: ρ_n ≤ M, ∀ n ∈ N_D
- Interdiction budget: Σ_{(i,j)∈A} x_ij ≤ K
