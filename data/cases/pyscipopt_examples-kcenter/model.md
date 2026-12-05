Sets
- V: set of planar nodes serving as both customers I = V and candidate facility sites J = V (data/nodes.csv: node)

Parameters
- (X_i, Y_i): planar coordinates of node i ∈ V (data/nodes.csv: x, y)
- c_{i,j} = √((X_j − X_i)^2 + (Y_j − Y_i)^2): Euclidean service distance between customer i ∈ I and facility site j ∈ J
- k: exact number of facilities to open (data/parameters.csv: num_facilities)

Variables
- z ≥ 0, continuous: maximum travel distance across all assigned customer–facility pairs
- y_j ∈ {0, 1}, binary: 1 if a facility is opened at site j, 0 otherwise, ∀ j ∈ J
- x_{i,j} ∈ {0, 1}, binary: 1 if customer i is assigned to facility site j, 0 otherwise, ∀ i ∈ I, j ∈ J

Objective
- min z

Constraints
- Customer assignment: Σ_{j∈J} x_{i,j} = 1, ∀ i ∈ I
- Facility opening link: x_{i,j} ≤ y_j, ∀ i ∈ I, j ∈ J
- Maximum distance bound: c_{i,j} · x_{i,j} ≤ z, ∀ i ∈ I, j ∈ J
- Facility count: Σ_{j∈J} y_j = k
