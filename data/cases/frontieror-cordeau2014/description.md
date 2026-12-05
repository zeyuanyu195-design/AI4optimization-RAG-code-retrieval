A single vehicle departs from a `depot` (`index = 0`) at time `0`, visits each of `n_customers` customers (`1..n`) on a complete directed graph exactly once without waiting, and returns to the depot. The planning horizon `[0, time_horizon_T]` is partitioned into `H` consecutive time periods `[T_h, T_{h+1}]` (`h = 0, ..., H - 1`) defined by `period_boundaries`, with `T_0 = 0` and `T_H = time_horizon_T` (if travel extends past `T_H`, period `H - 1` speeds continue to apply).

Every ordered pair of distinct locations `(i, j)` has a nonnegative Euclidean travel distance `distances[i][j]` (`L_{ij}`), free-flow speed `max_speeds_u_ij[i][j]`, and piecewise-constant period speeds `speeds_v_ijh[i][j][h]` (`v_{ijh} > 0`) during period `h`. Because speed changes at period boundaries, traversing arc `(i, j)` over time interval `[t_i, t_j]` covers distance `v_{ijh} * tau_{ijh}` during each period `h`, where `tau_{ijh} = |[t_i, t_j] cap [T_h, T_{h+1}]|` is the duration spent traversing `(i, j)` within period `h`, until total distance `sum_{h=0}^{H-1} v_{ijh} * tau_{ijh} = L_{ij}` is completed (satisfying the FIFO property).

Determine a single Hamiltonian tour starting and ending at the depot that minimizes total tour duration.

Available input files:
- data/instance.json: `parameters` (`n_customers`, `total_vertices`, `H`, `b_h`, `time_horizon_T`, `period_boundaries`), `depot` (`index`, `x`, `y`), `vertices` (`count`, `coordinates`, `zones`), and `arcs` (`distances`, `max_speeds_u_ij`, `speeds_v_ijh`, `delta_ijh`).
