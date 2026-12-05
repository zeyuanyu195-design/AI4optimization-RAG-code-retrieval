Sets
- `N`: directed network nodes (`data/instance.json: network.nodes`), indexed by `i`.
- `A = {0, ..., |arcs| - 1}`: physical directed arcs (`network.arcs`), indexed by `a` with tail `u_a = from_node` and head `v_a = to_node`.
- `K = {0, ..., |commodity_list| - 1}`: origin-destination commodities (`commodities.commodity_list`), indexed by `k`.

Parameters
- `d_a`: bandwidth capacity of physical arc `a in A` (`network.arcs[a].capacity`).
- `c_a`: unit flow cost on physical arc `a in A` (`network.arcs[a].cost`).
- `o_k, t_k`: origin and destination nodes of commodity `k in K` (`origin`, `destination`).
- `q_k`: bandwidth demand of commodity `k in K` (`demand`).
- `c^{art}_k`: unit rejection cost on commodity `k`'s artificial arc `(o_k, t_k)` (`artificial_arc_cost`).
- `b_{k,i}`: `1` if `i = o_k`, `-1` if `i = t_k`, `0` otherwise, for all `k in K`, `i in N`.

Variables
- `x_{k,a} in {0, 1}` (binary): `1` if commodity `k in K` routes its full demand `q_k` on physical arc `a in A`, `0` otherwise.
- `x^{art}_k in {0, 1}` (binary): `1` if commodity `k in K` is rejected via its artificial arc `(o_k, t_k)`, `0` otherwise.

Objective
- Minimize total demand-weighted routing and rejection cost:
  `min sum_{k in K} (sum_{a in A} c_a * q_k * x_{k,a} + c^{art}_k * q_k * x^{art}_k)`

Constraints
- Physical arc capacities:
  `sum_{k in K} q_k * x_{k,a} <= d_a`, for all `a in A`
- Node-commodity unsplittable flow conservation:
  `sum_{a in A : u_a = i} x_{k,a} - sum_{a in A : v_a = i} x_{k,a} + (1_{i = o_k} - 1_{i = t_k}) * x^{art}_k = b_{k,i}`, for all `k in K`, `i in N`
