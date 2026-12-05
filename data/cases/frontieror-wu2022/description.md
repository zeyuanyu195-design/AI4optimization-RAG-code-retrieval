A manufacturing company plans facility locations, single-source item assignments, and multi-period lot-sizing across candidate plants serving customers over a discrete horizon. Each plant can produce only a subset of items, and each customer orders a subset of items with known period demands. Opening a plant incurs a one-time fixed cost and unlocks its period time capacities.

Each item must be single-sourced to one open, capable plant that serves all customer demands for that item across the horizon. Producing a lot of an item at its assigned plant in period `t` requires a setup in period `t` (incurring setup cost and setup time) plus unit production cost and time. Units produced ahead of demand are held at the plant at per-unit period holding cost from `t` through `s - 1` before period-`s` demand, with zero initial inventory and no backlogging. In the interval network reformulation, variable `W_{j,k,t,ell}` gives the fraction of cumulative demand over `[t, ell]` produced in period `t`, governed by period-to-period flow conservation. Total setup and processing time at each plant in each period cannot exceed capacity (zero if closed). Delivering demands from an item's assigned plant incurs unit transportation costs. Minimize total plant opening, setup, production, holding, and transportation costs.

Available input files:
- `data/instance.json`:
  - `dimensions`: `{num_items, num_periods, num_plants, num_customers}`.
  - `plant_capabilities[j]`: 0-based capable plants `k` for item `j`.
  - `customer_item_demands[c]`: 0-based items `j` ordered by customer `c`.
  - `demand[j][c][t]`: demand of item `j` for customer `c` in period `t`.
  - `setup_cost`, `production_cost`, `holding_cost`, `setup_time`, `production_time`: 3D arrays `[j][k][t]`.
  - `capacity[k][t]`: time capacity of plant `k` in period `t`.
  - `plant_opening_cost[k]`: fixed opening cost of plant `k`.
  - `transportation_cost[j][c][k][t]`: unit shipping cost for item `j`, customer `c`, plant `k`, period `t`.
