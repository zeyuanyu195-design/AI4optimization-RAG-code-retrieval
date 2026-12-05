A specialty metallurgy plant schedules production of multiple alloy products on a single furnace across discrete planning periods to minimize total operational expenditure.

Because of strict purity rules, at most one product may be set up and cast on the furnace in any single period. Setting up product `i` in period `t` incurs a period- and product-specific fixed setup cost and allows continuous production up to product `i`'s per-period throughput capacity (`capacities[i - 1]`), at a unit production cost.

Each product begins prior to period 1 with zero inventory and zero backlog. In every period `t`, net starting position (prior inventory minus prior backlog) plus current production minus period demand equals ending inventory minus ending backlog, where excess units held at the end of period `t` incur a per-unit holding cost and unfulfilled units incur a per-unit backlog penalty cost. By the end of the final planning period, both ending inventory and ending backlog must equal zero for every product. Minimize the sum of production, setup, inventory holding, and backlog penalty costs across all products and periods.

Available input files:
- data/instance.json: `parameters` (`num_products`, `num_periods`, `capacities` list ordered by `product_id` 1..`num_products`) and `files`.
- data/demand.csv: product_id, period, demand.
- data/costs.csv: product_id, period, production_cost, setup_cost, holding_cost, backlog_cost.
