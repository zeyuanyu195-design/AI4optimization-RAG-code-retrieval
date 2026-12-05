Sets
- B: network buses (data/buses.csv: bus)
- E ⊆ B × B: symmetric bus adjacency relation constructed from undirected transmission lines (data/branches.csv: from_bus, to_bus), where (i, j) ∈ E iff (i, j) or (j, i) appears in branches.csv

Parameters
- None beyond network topology (B, E)

Variables
- x_i ∈ {0, 1}, binary: 1 if a PMU is installed at bus i, ∀ i ∈ B

Objective
- min Σ_{i∈B} x_i

Constraints
- Bus observability: x_i + Σ_{j∈B : (i,j)∈E} x_j ≥ 1, ∀ i ∈ B
