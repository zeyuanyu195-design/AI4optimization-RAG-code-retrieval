A brewery distributes integer crates of beer from its supply warehouses to customer bars as well as a dummy demand node representing unshipped warehouse surplus. Each warehouse has a maximum supply of crates available, and each destination node (including the dummy surplus node) has a minimum crate requirement that must be met.

Shipping one crate along any warehouse-to-destination route incurs a specified per-crate transportation cost (zero for routes to the dummy surplus destination), and route shipment quantities must be nonnegative integers.

Determine the integer number of crates to ship from each warehouse to each destination so that warehouse supplies are not exceeded, all destination demands are satisfied, and total transportation cost is minimized.

Available input files:
- data/warehouses.csv — supply warehouses with columns: warehouse, supply.
- data/bars.csv — demand destinations (bars and dummy surplus node) with columns: bar, demand.
- data/shipping_costs.csv — per-crate route shipping costs with columns: warehouse, bar, unit_cost.
