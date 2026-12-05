Sets
- N: network nodes (data/nodes.csv: node), containing a unique source s (role = source), sink t (role = sink), and intermediate transshipment subset N_T = N ∖ {s, t}
- A ⊆ N × N: directed arcs (data/arcs.csv: start_node, end_node)

Parameters
- c_ij: flow capacity of directed arc (i,j) (data/arcs.csv: capacity)

Variables
- f_ij ≥ 0, continuous: flow sent across directed arc (i,j), ∀ (i,j) ∈ A

Objective
- max Σ_{(i,j)∈A : j = t} f_ij

Constraints
- Arc capacity: f_ij ≤ c_ij, ∀ (i,j) ∈ A
- Flow conservation: Σ_{(i,k)∈A} f_ik − Σ_{(k,j)∈A} f_kj = 0, ∀ k ∈ N_T
