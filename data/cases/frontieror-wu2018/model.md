Sets
- `J = {0, ..., num_items - 1}`: items (`data/instance.json: num_items`), indexed by `j`.
- `T = {0, ..., num_periods - 1}`: planning periods (`data/instance.json: num_periods`), indexed by `t, q`.
- `M = {0, ..., num_machines - 1}`: nonidentical machines (`data/instance.json: num_machines`), indexed by `m`.
- `M_j subseteq M`: capable 0-based machines for item `j` (`m - 1` for `m` in `machine_capabilities[j]`).
- `F_m = {j in J : m in M_j}`: items producible on machine `m`.

Parameters
- `d_{j,t}`: demand of item `j` in period `t` (`demand[j][t]`).
- `I0_j`: initial inventory of item `j` (`initial_inventory[j]`, default `0`).
- `hc_j`: unit holding cost of item `j` per period (`holding_cost[j]`).
- `mm_j`: maximum machines allowed to set up item `j` per period (`max_machines_per_item_per_period[j]`).
- `C_{m,t}`: time capacity of machine `m` in period `t` (`capacity[m][t]`).
- `pt_{j,m}, st_{j,m}, sc_{j,m}, pc_{j,m}`: unit production time, setup time, setup cost, and unit production cost for item `j` on machine `m in M_j` (`production_time`, `setup_time`, `setup_cost`, `production_cost` at key `"item_{j+1}_machine_{m+1}"`).
- `BM_{j,m,t} = min(sum_{q=t..|T|-1} d_{j,q}, max(0, (C_{m,t} - st_{j,m}) / pt_{j,m}))` (using cumulative demand if `pt_{j,m} <= 0`): tight lot-size upper bound for item `j` on machine `m` in period `t`.

Variables
- `X_{j,m,t} >= 0` (continuous): production quantity of item `j` on machine `m in M_j` in period `t in T`.
- `I_{j,t} >= 0` (continuous): inventory of item `j` at the end of period `t in T`.
- `Y_{j,m,t} in {0, 1}` (binary): `1` if machine `m in M_j` is set up for item `j` in period `t in T`, `0` otherwise.

Objective
- Minimize total setup, production, and holding cost:
  `min sum_{j in J} sum_{t in T} (sum_{m in M_j} (sc_{j,m} * Y_{j,m,t} + pc_{j,m} * X_{j,m,t}) + hc_j * I_{j,t})`

Constraints
- Inventory flow balance:
  `sum_{m in M_j} X_{j,m,0} + I0_j - I_{j,0} = d_{j,0}`, for all `j in J`
  `sum_{m in M_j} X_{j,m,t} + I_{j,t-1} - I_{j,t} = d_{j,t}`, for all `j in J`, `t in T \ {0}`
- Machine time capacity:
  `sum_{j in F_m} (pt_{j,m} * X_{j,m,t} + st_{j,m} * Y_{j,m,t}) <= C_{m,t}`, for all `m in M`, `t in T`
- Setup forcing:
  if `BM_{j,m,t} > 1e-10`: `X_{j,m,t} - BM_{j,m,t} * Y_{j,m,t} <= 0`, else `X_{j,m,t} = 0` and `Y_{j,m,t} = 0`, for all `j in J`, `m in M_j`, `t in T`
- Maximum parallel machines per item-period:
  `sum_{m in M_j} Y_{j,m,t} <= mm_j`, for all `j in J`, `t in T`
