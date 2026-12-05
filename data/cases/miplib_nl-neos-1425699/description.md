A company must design a two-tier supply chain network linking `N1` upstream manufacturing plants (sources) through `N2` candidate distribution centers (hubs) to `N4` downstream customer demand areas. All plants manufacture an identical homogeneous product subject to individual plant production capacity limits, and every customer area requires at least its specified minimum demand. Although customer demographics record `N5` percentage points of male customers with distinct marketing preferences, those demographic attributes do not affect logistics capacities, demands, or costs.

Exactly `N3` candidate distribution centers must be selected and opened, incurring a site-specific fixed setup cost for each opened hub. Goods are produced and shipped in nonnegative integer units on both network tiers: primary shipments from plants to opened distribution centers, and secondary shipments from opened distribution centers to customers. Distribution centers hold no inventory, so total inflow from plants into each distribution center must equal its total outflow to customers, and no shipment may pass through an unopened distribution center.

Determine which `N3` distribution centers to open and the integer shipment quantities on both tiers to satisfy all customer demands within plant capacities at minimum total fixed hub setup and two-tier transportation cost.

Available input files:
- `data/parameters.csv` — scalar parameters with columns `parameter, value` (`N1`, `N2`, `N3`, `N4`, `N5`).
- `data/facility_production.csv` — headerless two-column table `(plant_id, max_capacity)` giving maximum production capacity per upstream plant.
- `data/cost1.csv` — headerless two-column table `(dc_id, fixed_cost)` giving fixed opening cost per candidate distribution center.
- `data/cost2.csv` — matrix with leading blank header cell followed by distribution center IDs; each row starts with `plant_id` and gives unit transportation costs from that plant to each distribution center.
- `data/cost3.csv` — matrix with leading blank header cell followed by customer IDs; each row starts with `dc_id` and gives unit transportation costs from that distribution center to each customer.
- `data/q.csv` — headerless two-column table `(customer_id, min_demand)` giving minimum required delivery quantity per customer.
