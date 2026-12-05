A national steel sector coordinates annual production, domestic input purchases, inter-regional rail shipments, imports, and exports across steel plants and domestic markets. Commodities are partitioned by role into raw materials, intermediate products, and final products.

At each plant, industrial processes transform raw materials and intermediate products into intermediates and final products according to signed input-output coefficients (negative for inputs consumed, positive for outputs produced). For every plant:
- net process output plus domestic purchases of each raw material must be at least zero;
- net process output of each intermediate product must be at least zero (intermediates cannot be traded across plants or markets);
- net process output of each final product must cover total domestic shipments from that plant to all markets plus exports from that plant.
Each plant also houses productive units with known annual capacities (zero if a unit is absent at that plant), and total capacity utilization across processes at every unit and plant cannot exceed available capacity.

Total national final-goods demand is inflated by raw_steel_equivalence_pct percent and split across domestic markets according to each market's demand_share_pct percentage: market j's requirement of each final product equals total_final_demand * (1 + raw_steel_equivalence_pct / 100) * (demand_share_pct_j / 100). Each market's requirement is met by domestic shipments from plants plus imports into that market. Total exports of each final product across all plants cannot exceed export_bound.

Whenever a rail distance (plant-to-market, import-to-market, or plant-to-export) is strictly positive, the unit rail transport rate equals rail_fixed_cost + rail_rate_per_km * distance; when distance is zero (co-located plant and market or port-side plant), the unit rail transport rate is zero. Minimize total net annual sector cost: domestic raw-material purchase costs plus domestic, import, and export rail transport costs plus import purchase costs, minus export sales revenue.

Available input files (paths relative to working directory):
- data/plants.csv — steel plants and rail distance to export port. Columns: plant, export_distance_km.
- data/markets.csv — domestic markets, demand share, and rail distance from import port. Columns: market, demand_share_pct, import_distance_km.
- data/commodities.csv — commodities by role (raw, intermediate, final) and unit prices. Columns: commodity, role, domestic_price, import_price, export_price.
- data/io_coefficients.csv — signed process input-output coefficients. Columns: commodity, process, coefficient.
- data/capacity_utilization.csv — productive unit usage per unit of process activity. Columns: unit, process, utilization.
- data/unit_capacities.csv — installed productive unit capacities by plant (missing pairs are zero). Columns: unit, plant, capacity.
- data/rail_distances.csv — plant-to-market rail distances (zero when co-located). Columns: plant, market, distance_km.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains total_final_demand, raw_steel_equivalence_pct, export_bound, rail_fixed_cost, rail_rate_per_km.
