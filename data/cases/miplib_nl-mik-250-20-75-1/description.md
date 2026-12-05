An edge-computing network operator coordinates computational workloads and capacity expansions across stations (compute nodes) to maximize net profit.

At each station, the operator may activate a binary local module ("lab" / premium module) that earns a station-specific profit and consumes a station-specific capacity load on that station. Across the network as a whole, the operator also chooses an integer number of batches to accept for each service product, up to that product's maximum batch limit; each accepted batch earns a unit profit and imposes a specified capacity load on every station according to the station-product consumption table.

Each station starts with a base capacity. To expand capacity, the operator can invest continuous nonnegative amounts in global architecture upgrade systems (up to each system's maximum level), where every unit of investment in any global system simultaneously adds 1 unit of capacity to every station at a system-specific unit cost. In addition, each station can lease an integer number of local expansion generators (up to the per-station generator limit), where each leased generator adds `generator_capacity` units of capacity to that station alone at cost `generator_cost`. On every station, total load from the local module and all accepted product batches cannot exceed the station's base capacity plus total global system capacity plus local generator capacity. Maximize total profit from activated station modules and accepted product batches minus global system investment costs and local generator leasing costs.

Available input files:
- data/stations.csv: id, lab_value, lab_load, base_capacity.
- data/products.csv: id, unit_value, max_batches.
- data/production_consumption.csv: station_id, product_id, load.
- data/global_systems.csv: id, cost, max_level.
- data/parameters.csv: parameter, value (n, m, k, generator_capacity, generator_cost, max_generators).
