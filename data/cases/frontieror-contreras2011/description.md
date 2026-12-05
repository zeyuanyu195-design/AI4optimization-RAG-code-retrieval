A logistics network operates over `n` nodes, where every node serves both as an origin/destination of commodity flow and as a candidate hub location. Every ordered node pair `(i, j)` generates a known flow volume `W_{i,j}`, and pairwise distances `d_{i,j}` satisfy the triangle inequality. Opening a hub at node `k` incurs a fixed setup cost `f_k` and provides incoming-flow capacity `b_k`.

Every node must be single-assigned to one open hub (with each open hub assigned to itself). All commodity flow from origin `i` to destination `j` travels along a three-leg hub path `i -> k -> m -> j`, where `k` is origin `i`'s assigned hub and `m` is destination `j`'s assigned hub. Routing `W_{i,j}` via hub pair `(k, m)` costs `W_{i,j} * (chi * d_{i,k} + alpha * d_{k,m} + delta * d_{m,j})`, combining collection (`chi`), discounted inter-hub transfer (`alpha`), and distribution (`delta`) distance rates. For each origin-destination pair `(i, j)`, path weights sum to `1` and must match the binary node-to-hub assignments on both the origin side and the destination side. Total outgoing flow `O_i = sum_j W_{i,j}` across all nodes assigned to hub `k` cannot exceed `b_k` when hub `k` is open (zero if closed), and aggregate capacity across all opened hubs must be at least total network flow `D`. Minimize total hub setup and flow routing costs.

Available input files:
- `data/instance.json`: JSON object containing:
  - `n`: integer number of nodes.
  - `flow_matrix`: 2D array `W[i][j]` of flow from node `i` to node `j`.
  - `distance_matrix`: 2D array `d[i][j]` of distance from node `i` to node `j`.
  - `outgoing_flow`: list `O[i]` of total outgoing flow from node `i`.
  - `total_flow_D`: scalar total flow `D` across the network.
  - `setup_costs`: list `f[k]` of fixed hub setup cost at node `k`.
  - `capacities`: list `b[k]` of hub capacity at node `k`.
  - `cost_parameters`: dict with `collection_cost_chi`, `transfer_cost_alpha`, and `distribution_cost_delta`.
