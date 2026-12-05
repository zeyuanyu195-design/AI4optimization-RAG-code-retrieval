A distributor moves two products (milk and kiwifruit) around a network of regional nodes. Some nodes can source a product locally, up to a capacity and at a cost per unit sourced. Some nodes have a demand for a product that must be met exactly. Products can be shipped along directed shipping lanes between nodes; each lane is listed per product with its distance, and shipping one unit of a product costs that product's cost per kilometre times the lane distance. Each origin–destination lane has a common capacity that limits the total quantity of all products shipped on it.

For every node and product that is connected to the shipping network, the quantity sourced at the node plus the quantity shipped in, minus the quantity shipped out, must equal the node's demand for that product (zero if no demand is listed).

Decide how much of each product to source at each node and how much to ship on each lane, so as to minimize total sourcing plus shipping cost.

Available input files (paths relative to working directory):
- data/products.csv — one row per product. Columns: product, cost_per_km (shipping cost per unit per kilometre).
- data/shipping.csv — one row per lane and product that may be shipped. Columns: origin, destination, product, distance_km.
- data/supply.csv — one row per node and product that can be sourced. Columns: origin, product, capacity (maximum units), cost (per unit).
- data/demand.csv — one row per node and product with demand. Columns: destination, product, demand (units).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains arc_capacity (maximum total units of all products per origin–destination lane).
