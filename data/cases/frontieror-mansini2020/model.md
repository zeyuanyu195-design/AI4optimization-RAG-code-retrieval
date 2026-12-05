Sets
- `I`: disjoint item groups (`instance.json`: `groups`, indexed by `group_id`)
- `J_i`: candidate items in group `i in I` (`instance.json`: `groups[i].items`, indexed by `item_id`)
- `K = {0, ..., m - 1}`: shared resources (`instance.json`: `parameters.m_resources`)

Parameters
- `c_k >= 0`: capacity of resource `k in K` (`instance.json`: `capacities[k]`)
- `p_{i,j} >= 0`: profit of item `j in J_i` in group `i in I` (`instance.json`: `profit`)
- `w_{i,j,k} >= 0`: consumption of resource `k in K` by item `j in J_i` in group `i in I` (`instance.json`: `weights[k]`)

Variables
- `x_{i,j} in {0, 1}`: 1 if item `j in J_i` is chosen from group `i in I`, for all `i in I`, `j in J_i`

Objective
- `max sum_{i in I} sum_{j in J_i} p_{i,j} * x_{i,j}`

Constraints
- Resource capacity: `sum_{i in I} sum_{j in J_i} w_{i,j,k} * x_{i,j} <= c_k`, for all `k in K`
- Multiple-choice group selection: `sum_{j in J_i} x_{i,j} = 1`, for all `i in I`
