Sets
- `J = {0..num_items-1}` (items `j`), `T = {0..num_periods-1}` (periods `t, ell, s, p`), `K = {0..num_plants-1}` (plants `k`), `C = {0..num_customers-1}` (customers `c`) from `dimensions`.
- `K_j` (`plant_capabilities[j]`): capable plants for `j`; `J_k = {j in J : k in K_j}`; `C_j = {c in C : j in customer_item_demands[c]}`.

Parameters
- `d_{j,c,t}` (`demand[j][c][t]`); `td_{j,t} = sum_{c in C_j} d_{j,c,t}`; `sd_{j,t,ell} = sum_{s=t..ell} td_{j,s}` (`t <= ell`).
- `sc_{j,k,t}, pc_{j,k,t}, hc_{j,k,t}, st_{j,k,t}, pt_{j,k,t}` (`setup_cost`, `production_cost`, `holding_cost`, `setup_time`, `production_time` at `[j][k][t]`).
- `cap_{k,t}` (`capacity[k][t]`); `fc_k` (`plant_opening_cost[k]`); `tc_{j,c,k,t}` (`transportation_cost[j][c][k][t]`).
- `tr_{j,k} = sum_{t in T} sum_{c in C_j} d_{j,c,t} * tc_{j,c,k,t}`.
- `cv_{j,k,t,ell} = pc_{j,k,t} * sd_{j,t,ell} + sum_{s=t+1..ell} (sum_{p=t..s-1} hc_{j,k,p}) * td_{j,s}` (`t <= ell`).

Variables
- `Z_k in {0, 1}` (binary): `1` if plant `k in K` is open.
- `U_{j,k} in {0, 1}` (binary): `1` if item `j` is assigned to `k in K_j`.
- `Y_{j,k,t} in {0, 1}` (binary): `1` if item `j` is set up at `k in K_j` in `t in T`.
- `W_{j,k,t,ell} >= 0` (continuous): fraction of `[t, ell]` (`t <= ell`) demand for `j` produced at `k in K_j` in `t`.

Objective
- `min sum_{k in K} fc_k * Z_k + sum_{j in J} sum_{k in K_j} (tr_{j,k} * U_{j,k} + sum_{t in T} (sc_{j,k,t} * Y_{j,k,t} + sum_{ell=t..|T|-1} cv_{j,k,t,ell} * W_{j,k,t,ell}))`

Constraints
- Single-sourcing: `sum_{k in K_j} U_{j,k} = 1`, for all `j in J`
- Plant opening: `U_{j,k} - Z_k <= 0`, for all `j in J`, `k in K_j`
- Setup-location: `Y_{j,k,t} - U_{j,k} <= 0`, for all `j in J`, `k in K_j`, `t in T`
- Horizon start: `sum_{k in K_j} sum_{t in T} W_{j,k,0,t} = 1`, for all `j in J`
- Flow balance: `sum_{ell=0..t-1} W_{j,k,ell,t-1} - sum_{ell=t..|T|-1} W_{j,k,t,ell} = 0`, for all `j in J`, `k in K_j`, `t in T \ {0}`
- Capacity: `sum_{j in J_k} (st_{j,k,t} * Y_{j,k,t} + sum_{ell=t..|T|-1} pt_{j,k,t} * sd_{j,t,ell} * W_{j,k,t,ell}) - cap_{k,t} * Z_k <= 0`, for all `k in K`, `t in T`
- Setup forcing: `sum_{ell=t..|T|-1} W_{j,k,t,ell} - Y_{j,k,t} <= 0`, for all `j in J`, `k in K_j`, `t in T`
