Sets
- N: network nodes — mills, transshipment hubs, and customer cities (data/nodes.csv: node)
- A ⊆ N × N: directed transportation arcs (i, j) (data/arcs.csv: origin, destination)

Parameters
- s_n: steel supply available at node n (data/nodes.csv: supply)
- d_n: steel demand required at node n (data/nodes.csv: demand)
- c_{i,j}: shipping cost per ton on arc (i, j) ∈ A (data/arcs.csv: unit_cost)
- l_{i,j}: minimum required shipment on arc (i, j) ∈ A (data/arcs.csv: min_flow)
- u_{i,j}: maximum shipment capacity on arc (i, j) ∈ A (data/arcs.csv: max_flow)

Variables
- l_{i,j} ≤ x_{i,j} ≤ u_{i,j}, integer: tons of steel shipped along directed arc (i, j), ∀ (i, j) ∈ A

Objective
- min Σ_{(i,j)∈A} c_{i,j} · x_{i,j}

Constraints
- Flow conservation at each node: Σ_{(i,n)∈A} x_{i,n} − Σ_{(n,j)∈A} x_{n,j} ≥ d_n − s_n, ∀ n ∈ N
