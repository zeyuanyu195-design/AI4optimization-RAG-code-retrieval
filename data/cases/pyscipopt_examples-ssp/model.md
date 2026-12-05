Sets
- V: set of nodes in the undirected graph (data/nodes.csv: node)
- E ⊆ V × V: set of undirected conflict edges (u, v) between incompatible node pairs (data/edges.csv: u, v)

Parameters
- Unit cardinality weight 1 per selected node i ∈ V, and pairwise conflict limit 1 per edge (u, v) ∈ E

Variables
- x_i ∈ {0, 1}, binary: 1 if node i is selected in the stable set, 0 otherwise, ∀ i ∈ V

Objective
- max Σ_{i∈V} x_i

Constraints
- Edge conflict (pairwise independence): x_u + x_v ≤ 1, ∀ (u, v) ∈ E
