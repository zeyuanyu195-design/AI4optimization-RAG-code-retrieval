Sets
- V: network nodes (unique node IDs in data/capacities.csv: from_node, to_node)

Parameters
- c_{i,j}: flow capacity on ordered pair (i, j) (data/capacities.csv: capacity)
- s: source node (data/parameters.csv: source_node)
- t: sink node (data/parameters.csv: sink_node)

Variables
- f_{i,j} ≥ 0, continuous: flow sent from node i to node j, ∀ i ∈ V, j ∈ V

Objective
- max Σ_{j∈V} f_{s,j}

Constraints
- Arc capacity: f_{i,j} ≤ c_{i,j}, ∀ i ∈ V, j ∈ V
- Flow conservation: Σ_{j∈V} f_{i,j} − Σ_{j∈V} f_{j,i} = 0, ∀ i ∈ V \ {s, t}
