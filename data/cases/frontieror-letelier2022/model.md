Sets
- `V_all`: all nodes (`instance.json: items[].item_id`), including `src` (`source_item_id`), `snk` (`sink_item_id`), and real items `V = {i in V_all : type = "treatment"}` (`n = |V|`)
- `P = {1, ..., T}`: periods (`parameters.T`); `B = {0, ..., L_max - 1}`: bin indices, where `L_max = n` if `parameters.L == "infinity"` else `int(parameters.L)`
- `A`: directed lag arcs `(u, v)` (`instance.json: arcs`), with real-item subset `A_V = {(i, j) in A : i in V, j in V}`
- `P_i = {p in P : es_i <= p <= ls_i}`: feasible periods for item `i in V` from longest-path distances `d(u, v)` on `(V_all, A)`

Parameters
- `W`: bin capacity (`parameters.W`); `w_i`: item weight (`items[].weight`)
- `l_{u,v}`: integer time lag on arc `(u, v) in A` (`arcs[].lag`)
- `es_i = max(1, d(src, i))` (`1` if no `src -> i` path), `ls_i = min(T, T + 1 - d(i, snk))` (`T` if no `i -> snk` path), `for all i in V`

Variables
- `x_{i,b,p} in {0, 1}`: 1 if item `i` is packed into bin `b` in period `p`, `for all i in V, b in B, p in P_i`
- `u_{b,p} in {0, 1}`: 1 if bin `b` is used in period `p`, `for all b in B, p in P`

Objective
- `min sum_{b in B, p in P} u_{b,p}`

Constraints
- Single assignment: `sum_{b in B, p in P_i} x_{i,b,p} = 1, for all i in V`
- Bin-period capacity: `sum_{i in V : p in P_i} w_i x_{i,b,p} <= W u_{b,p}, for all b in B, p in P` with `{i in V : p in P_i} != empty`
- Inter-item time lags: `l_{i,j} + sum_{p in P_i, b in B} p x_{i,b,p} <= sum_{p in P_j, b in B} p x_{j,b,p}, for all (i, j) in A_V`
- Bin symmetry breaking: `u_{b,p} >= u_{b+1,p}, for all p in P, b in {0, ..., L_max - 2}`
