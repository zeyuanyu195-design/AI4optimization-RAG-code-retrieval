Sets
- N: nodes (data/nodes.csv: node)
- A ⊆ N × N: directed arcs (data/arcs.csv: start, end)
- A^U = {(i,j) ∈ A : u_ij ≥ 0}: arcs with an upper limit; A^L = {(i,j) ∈ A : l_ij ≥ 0}: arcs with a lower limit

Parameters
- b_n: required inflow minus outflow at node n (nodes.csv: imbalance)
- c_ij: cost per unit of flow on arc (i,j) (arcs.csv: cost)
- u_ij: flow upper limit, −1 = none (arcs.csv: upper_bound)
- l_ij: flow lower limit, −1 = none (arcs.csv: lower_bound)

Variables
- y_ij ≥ 0, continuous: flow on arc (i,j), ∀ (i,j) ∈ A

Objective
- min Σ_{(i,j)∈A} c_ij · y_ij

Constraints
- Flow balance: Σ_{(k,n)∈A} y_kn − Σ_{(n,k)∈A} y_nk = b_n, ∀ n ∈ N
- Upper limit: y_ij ≤ u_ij, ∀ (i,j) ∈ A^U
- Lower limit: y_ij ≥ l_ij, ∀ (i,j) ∈ A^L
