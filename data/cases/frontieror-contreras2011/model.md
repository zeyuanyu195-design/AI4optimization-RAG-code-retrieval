Sets
- `N = {0, ..., n - 1}`: network nodes and candidate hubs (`data/instance.json: n`), indexed by `i, j, k, m`.

Parameters
- `W_{i,j}`: commodity flow from `i` to `j` (`flow_matrix[i][j]`).
- `d_{i,j}`: distance from `i` to `j` (`distance_matrix[i][j]`).
- `O_i`: total outgoing flow from node `i` (`outgoing_flow[i]`); `D`: total network flow (`total_flow_D`).
- `f_k`: fixed setup cost of opening a hub at `k` (`setup_costs[k]`).
- `b_k`: incoming-flow capacity of hub `k` (`capacities[k]`).
- `chi, alpha, delta`: collection, inter-hub transfer, and distribution cost rates (`cost_parameters: collection_cost_chi, transfer_cost_alpha, distribution_cost_delta`).
- `F_{i,j,k,m} = W_{i,j} * (chi * d_{i,k} + alpha * d_{k,m} + delta * d_{m,j})`: cost of routing `(i, j)` flow via hubs `k` and `m`.

Variables
- `z_{i,k} in {0, 1}` (binary): `1` if node `i in N` is assigned to hub `k in N` (`z_{k,k} = 1` indicates a hub is opened at `k`).
- `x_{i,j,k,m} >= 0` (continuous): fraction of flow `(i, j)` routed via origin hub `k` and destination hub `m`, for all `i, j, k, m in N`.

Objective
- Minimize total hub setup and four-index routing cost:
  `min sum_{k in N} f_k * z_{k,k} + sum_{i in N} sum_{j in N} sum_{k in N} sum_{m in N} F_{i,j,k,m} * x_{i,j,k,m}`

Constraints
- Path convexity: `sum_{k in N} sum_{m in N} x_{i,j,k,m} = 1`, for all `i, j in N`
- Assignment to open hubs: `z_{i,k} - z_{k,k} <= 0`, for all `i, k in N`
- Origin-hub routing link: `sum_{m in N} x_{i,j,k,m} - z_{i,k} = 0`, for all `i, j, k in N`
- Destination-hub routing link: `sum_{k in N} x_{i,j,k,m} - z_{j,m} = 0`, for all `i, j, m in N`
- Hub capacity: `sum_{i in N} O_i * z_{i,k} - b_k * z_{k,k} <= 0`, for all `k in N`
- Aggregate hub capacity: `sum_{k in N} b_k * z_{k,k} >= D`
