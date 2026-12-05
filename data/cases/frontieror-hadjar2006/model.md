Sets
- `T`: timetabled trips (`instance.json: tasks[].id`)
- `K`: depots (`instance.json: depots[].id`)
- `A_tt`: compatible consecutive trip pairs `(i, j)` (`compatible_pairs`), with successor/predecessor sets `delta^+_tt(i) = {j : (i, j) in A_tt}` and `delta^-_tt(i) = {p : (p, i) in A_tt}`
- `A_dt`: feasible depot pull-out pairs `(k, j)` (`depot_to_task_costs`); `A_td`: feasible depot pull-in pairs `(i, k)` (`task_to_depot_costs`)

Parameters
- `v_k`: maximum vehicle capacity of depot `k in K` (`depots[].capacity`)
- `c^{tt}_{i,j}`: deadhead cost on compatible pair `(i, j) in A_tt` (`compatible_pairs[].cost`)
- `c^{dt}_{k,j}`: pull-out cost (including vehicle penalty) from depot `k` to trip `j` (`depot_to_task_costs[].cost`)
- `c^{td}_{i,k}`: pull-in cost (including vehicle penalty) from trip `i` to depot `k` (`task_to_depot_costs[].cost`)

Variables
- `x^{tt}_{i,j,k} in {0, 1}`: 1 if a vehicle from depot `k` serves trip `j` immediately after trip `i`, `for all (i, j) in A_tt, k in K`
- `x^{dt}_{k,j} in {0, 1}`: 1 if a vehicle from depot `k` starts its duty with trip `j`, `for all (k, j) in A_dt`
- `x^{td}_{i,k} in {0, 1}`: 1 if a vehicle from depot `k` ends its duty after trip `i`, `for all (i, k) in A_td`

Objective
- `min sum_{(i,j) in A_tt, k in K} c^{tt}_{i,j} x^{tt}_{i,j,k} + sum_{(k,j) in A_dt} c^{dt}_{k,j} x^{dt}_{k,j} + sum_{(i,k) in A_td} c^{td}_{i,k} x^{td}_{i,k}`

Constraints
- Trip coverage: `sum_{k in K} (sum_{j in delta^+_tt(i)} x^{tt}_{i,j,k} + x^{td}_{i,k} [(i,k) in A_td]) = 1, for all i in T`
- Depot capacity: `sum_{j in T : (k,j) in A_dt} x^{dt}_{k,j} <= v_k, for all k in K` (when pull-out arcs exist)
- Trip flow conservation per depot: `x^{dt}_{k,i} [(k,i) in A_dt] + sum_{p in delta^-_tt(i)} x^{tt}_{p,i,k} - sum_{j in delta^+_tt(i)} x^{tt}_{i,j,k} - x^{td}_{i,k} [(i,k) in A_td] = 0, for all k in K, i in T`
- Depot flow conservation: `sum_{i in T : (i,k) in A_td} x^{td}_{i,k} - sum_{j in T : (k,j) in A_dt} x^{dt}_{k,j} = 0, for all k in K`
