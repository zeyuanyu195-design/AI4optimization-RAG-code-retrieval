Sets
- `T`: tasks (keys of `instance.json`: `task_processing_times`)
- `S = {1, ..., S*}`: serial workstations (`num_stations`)
- `Theta subset T x T`: immediate precedence arcs (`precedence_arcs`); `A(i)`, `B(i)`: all transitive predecessors and successors of task `i`
- `S(i) = {E_i, ..., L_i}`: feasible stations for task `i`; `T(s) = {i in T : s in S(i)}`: candidate tasks at station `s`

Parameters
- `c`: cycle time (`instance.json`: `cycle_time`)
- `S*`: fixed number of stations (`instance.json`: `num_stations`)
- `p_i`: processing time of task `i` (`instance.json`: `task_processing_times`)
- `E_i^0, L_i^0`: provided station bounds (`instance.json`: `earliest_station`, `latest_station`)
- `E_i^c = max(1, ceil((sum_{k in A(i)} p_k + p_i) / c))`, `L_i^c = min(S*, S* + 1 - ceil((p_i + sum_{k in B(i)} p_k) / c))`
- `E_i = max(E_i^c, E_i^0)`, `L_i = min(L_i^c, L_i^0)` (reset to `(E_i^c, L_i^c)` if `E_i > L_i`)
- `z_lb = floor((c * S* - sum_{i in T} p_i) / c)`: aggregate slack lower bound on maximum idle time

Variables
- `x_{s,i} in {0, 1}`: 1 if task `i` is assigned to station `s`, for all `i in T`, `s in S(i)`
- `z_max >= 0`, continuous: maximum idle time across all workstations

Objective
- `min z_max`

Constraints
- Task assignment: `sum_{s=E_i}^{L_i} x_{s,i} = 1`, for all `i in T`
- Precedence ordering: `sum_{s=E_i}^{L_i} s * x_{s,i} - sum_{s=E_j}^{L_j} s * x_{s,j} <= 0`, for all `(i, j) in Theta`
- Station cycle-time capacity: `sum_{i in T(s)} p_i * x_{s,i} <= c`, for all `s in S` with `T(s) != empty`
- Worst-case station idle time: `sum_{i in T(s)} p_i * x_{s,i} + z_max >= c`, for all `s in S`
- Slack lower bound (included when `z_lb > 0`): `z_max >= z_lb`
