A retail supermarket chain is opening supermarkets at known planar locations and must decide how many warehouses to construct and which candidate warehouse sites to select to supply them. Opening a warehouse at a candidate site incurs a site-specific fixed construction cost (in millions of GBP).

Each supermarket's full supply requirement must be met by the opened warehouses, and a supermarket's demand may be split fractionally across multiple open warehouses. A warehouse can ship to a supermarket only if that warehouse is built. The cost of supplying a supermarket's full demand from a candidate warehouse site (in millions of GBP over the multi-year operating horizon) equals a fixed shipping cost per unit of Euclidean distance multiplied by the Euclidean distance between the supermarket's coordinates and the warehouse site's coordinates; shipping a fraction of a supermarket's demand incurs that same fraction of the full-supply shipping cost.

Determine which candidate warehouse sites to build and what fraction of each supermarket's supply to ship from each built warehouse so as to minimize the sum of fixed warehouse construction costs and total shipping costs (in millions of GBP).

Available input files (paths relative to working directory):
- data/customers.csv — one row per supermarket location. Columns: customer, x_coord, y_coord.
- data/facilities.csv — one row per candidate warehouse site. Columns: facility, x_coord, y_coord, setup_cost (millions of GBP).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains cost_per_mile (millions of GBP per unit of Euclidean distance for full customer supply).
