Sets
- B: network buses (data/buses.csv: bus)
- E ⊆ B × B: symmetric bus adjacency relation constructed from undirected transmission lines (data/branches.csv: from_bus, to_bus), where (i, j) ∈ E iff (i, j) or (j, i) appears in branches.csv

Parameters
- K: maximum number of PMUs that can be installed (data/parameters.csv: max_pmus)

Variables
- x_i ∈ {0, 1}, binary: 1 if a PMU is installed at bus i, ∀ i ∈ B
- α_i ∈ {0, 1}, binary: 1 if bus i is observable, ∀ i ∈ B

Objective
- max Σ_{i∈B} α_i

Constraints
- PMU budget limit: Σ_{i∈B} x_i ≤ K
- Bus observability condition: x_i + Σ_{j∈B : (i,j)∈E} x_j ≥ α_i, ∀ i ∈ B
