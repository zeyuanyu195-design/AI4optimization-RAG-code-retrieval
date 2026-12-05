A manufacturer plans production of multiple items over a discrete multi-period planning horizon using several nonidentical parallel machines. Each item can only be produced on a designated subset of capable machines, and each machine can process only its compatible items. Every item's period demand must be met on time without backlogging, using current-period production across capable machines plus inventory carried over from the preceding period (starting from a given initial inventory, zero if omitted).

Producing any positive quantity of an item on a capable machine in a period requires a setup on that machine in that period, incurring a machine-item setup cost and consuming machine setup time, in addition to per-unit production cost and per-unit processing time. When a setup occurs, the lot size on that machine in that period cannot exceed the smaller of the item's cumulative demand from that period through the end of the horizon and the units producible within the machine's remaining period capacity after deducting setup time. In every period, total processing and setup time on each machine cannot exceed its available time capacity, and the number of machines set up for any single item cannot exceed that item's per-period machine limit. Inventory held at the end of each period incurs a per-unit holding cost. Production and inventory quantities are continuous nonnegative values, while setup choices are binary.

Determine period-by-period machine setups, production quantities, and ending inventories to minimize the sum of setup, variable production, and inventory holding costs over the horizon.

Available input files:
- `data/instance.json`: JSON object containing:
  - `num_items`, `num_periods`, `num_machines`: integer counts of items, periods, and machines.
  - `machine_capabilities`: list (by 0-based item index `j`) of 1-based capable machine indices.
  - `max_machines_per_item_per_period`: list (by item `j`) of maximum simultaneous machines allowed per period.
  - `demand`: 2D list `demand[j][t]` of item `j` demand in period `t`.
  - `holding_cost`: list `holding_cost[j]` of unit period-end holding cost for item `j`.
  - `capacity`: 2D list `capacity[m][t]` of available time capacity on machine `m` in period `t`.
  - `production_time`, `setup_time`, `setup_cost`, `production_cost`: dicts keyed by `"item_{j+1}_machine_{m+1}"` giving unit processing time, setup time, setup cost, and unit production cost for capable pairs.
  - `initial_inventory` (optional): list of initial inventories by item `j` before the first period (defaults to `0.0`).
