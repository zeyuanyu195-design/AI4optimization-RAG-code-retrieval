Sets
- `J`: jobs sorted by `id` (`instance.json`: `jobs`)
- `K = {0, ..., m - 1}`: identical parallel machines (`instance.json`: `parameters.m`)
- `P = {(i, j) in J x J : i < j}`: ordered pairs of distinct jobs

Parameters
- `m`: number of parallel machines (`instance.json`: `parameters.m`)
- `p_j, w_j, d_j`: processing time, priority weight, and due date of job `j` (`instance.json`: `jobs`)
- `p_max = max_{j in J} p_j`; `H`: planning horizon (`instance.json`: `time_horizon`, or `floor((sum_{j in J} p_j - p_max) / m) + p_max`)
- `M = H`: big-M disjunctive sequencing constant

Variables
- `a_{j,k} in {0, 1}`: 1 if job `j` is assigned to machine `k`, for all `j in J`, `k in K`
- `0 <= S_j <= H - p_j`, continuous: start time of job `j`, for all `j in J`
- `T_j >= 0`, continuous: tardiness of job `j`, for all `j in J`
- `b_{i,j,k}, b_{j,i,k} in {0, 1}`: 1 if jobs `i` and `j` are both assigned to machine `k` and `i` precedes `j` (or `j` precedes `i`), for all `(i, j) in P`, `k in K`

Objective
- `min sum_{j in J} w_j * T_j`

Constraints
- Machine assignment: `sum_{k in K} a_{j,k} = 1`, for all `j in J`
- Tardiness lower bound: `T_j - S_j >= p_j - d_j`, for all `j in J`
- Pairwise machine-order linking, for all `(i, j) in P`, `k in K`:
  - `b_{i,j,k} <= a_{i,k}`, `b_{i,j,k} <= a_{j,k}`, `b_{j,i,k} <= a_{i,k}`, `b_{j,i,k} <= a_{j,k}`
  - `b_{i,j,k} + b_{j,i,k} >= a_{i,k} + a_{j,k} - 1`
  - `b_{i,j,k} + b_{j,i,k} <= 1`
- Disjunctive non-overlap, for all `(i, j) in P`, `k in K`:
  - `S_j - S_i + M * b_{i,j,k} <= M - p_i` (equivalently `S_j >= S_i + p_i - M * (1 - b_{i,j,k})`)
  - `S_i - S_j + M * b_{j,i,k} <= M - p_j` (equivalently `S_i >= S_j + p_j - M * (1 - b_{j,i,k})`)
