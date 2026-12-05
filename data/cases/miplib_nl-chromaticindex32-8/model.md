Sets
- `K = {0, ..., n - 1}`: server clusters (`data/parameters.csv`: `n`)
- `V = {0, ..., 12n - 1}`: processing units `v = 12k + u` (`k in K`, `u in {0, ..., 11}`)
- `E`: undirected network links `e = (u, v)` (`u < v`) generated per `k in K` from primary cycle `(0,1,2,3,4,5,6)`, secondary cycle `(7,9,11,8,10)`, bridges `{(0,7), (2,8), (5,10), (6,11)}`, cluster-specific bridge `(4,9)` if `k = 0` else `(3,9)`, and inter-cluster trunk `(12(k-1)+1, 12k+4)` for `k >= 1`
- `delta(v) subset E`: set of links incident to vertex `v in V`
- `C = {0, ..., Delta}`: candidate channels `c`, where `Delta = max_{v in V} |delta(v)| = 3` (Vizing upper bound `Delta + 1` colors)

Parameters
- `n`: number of 12-unit server clusters (`data/parameters.csv`: `n`)

Variables
- `x_{e,c} in {0, 1}`: binary variable equal to 1 if link `e` is assigned channel `c`, for all `e in E, c in C`
- `u_c in {0, 1}`: binary variable equal to 1 if channel `c` is used by at least one link, for all `c in C`

Objective
- Minimize the number of distinct channels used:
  `min sum_{c in C} u_c`

Constraints
- Single channel per link: `sum_{c in C} x_{e,c} = 1`, for all `e in E`
- Conflict-free incidence and channel activation: `sum_{e in delta(v)} x_{e,c} - u_c <= 0`, for all `v in V, c in C`
