Sets
- B: network buses (data/buses.csv: bus)
- E ⊆ B × B: symmetric bus adjacency relation constructed from undirected transmission lines (data/branches.csv: from_bus, to_bus), where (i, j) ∈ E iff (i, j) or (j, i) appears in branches.csv

Parameters
- c_0: fixed base cost per installed PMU (data/parameters.csv: base_pmu_cost)
- c_1: incremental channel cost per incident transmission line (data/parameters.csv: channel_cost_per_line)
- c_i = c_0 + c_1 · Σ_{j∈B : (i,j)∈E} 1: total cost of installing a PMU at bus i, ∀ i ∈ B

Variables
- x_i ∈ {0, 1}, binary: 1 if a PMU is installed at bus i, ∀ i ∈ B

Objective
- min Σ_{i∈B} c_i · x_i

Constraints
- Bus observability: x_i + Σ_{j∈B : (i,j)∈E} x_j ≥ 1, ∀ i ∈ B
