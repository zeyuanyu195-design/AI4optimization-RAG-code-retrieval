A computer manufacturer decides which candidate assembly plants to open and how many integer units of computers to ship from opened plants to retail stores. Opening a candidate plant incurs a site-specific fixed operating cost and unlocks its maximum production capacity; an unopened plant cannot ship any units.

Each retail store has a required unit demand that must be met by total incoming shipments across all plants, and shipping one computer along a plant-to-store route incurs a given per-unit transportation cost. Shipment quantities on every route must be nonnegative integers.

Choose the binary plant-opening decisions and integer plant-to-store shipment quantities to satisfy all store demands within opened plant capacities at minimum combined fixed plant cost and transportation cost.

Available input files:
- data/plants.csv — candidate plants with columns: plant, capacity, fixed_cost.
- data/stores.csv — retail stores with columns: store, demand.
- data/shipping_costs.csv — per-unit route shipping costs with columns: plant, store, unit_cost.
