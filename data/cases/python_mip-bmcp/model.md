Sets
- N: transmitter nodes (data/nodes.csv: node)
- U = {0, 1, …, K − 1}: candidate 0-based frequency channel indices, where K = Σ_{i∈N} Σ_{j∈N} d_{i,j} + Σ_{i∈N} r_i

Parameters
- r_i: number of channels required at node i ∈ N (data/nodes.csv: required_channels)
- d_{i,j}: minimum channel separation distance from node i ∈ N to node j ∈ N, including intra-node diagonal d_{i,i} (data/channel_distances.csv: min_distance)

Variables
- x_{i,c} ∈ {0, 1}, binary: 1 if channel c ∈ U is assigned to node i ∈ N, 0 otherwise, ∀ i ∈ N, c ∈ U
- z ≥ 0, continuous: maximum utilized channel number (1-based spectrum span)

Objective
- min z

Constraints
- Node channel demand: Σ_{c∈U} x_{i,c} = r_i, ∀ i ∈ N
- Inter-node interference separation: x_{i,c_1} + x_{j,c_2} ≤ 1, ∀ i, j ∈ N (i ≠ j), ∀ c_1, c_2 ∈ U with c_1 ≤ c_2 < c_1 + d_{i,j}
- Intra-node interference separation: x_{i,c_1} + x_{i,c_2} ≤ 1, ∀ i ∈ N, ∀ c_1, c_2 ∈ U with c_1 < c_2 < c_1 + d_{i,i}
- Spectrum span lower bound: z − (c + 1) · x_{i,c} ≥ 0, ∀ i ∈ N, c ∈ U
