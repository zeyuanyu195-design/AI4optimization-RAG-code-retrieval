A steel producer ships multiple steel products from origin mills to destination markets. Each location in the network is classified as either an origin or a destination. Every origin mill has a limited supply available for each product, and every destination market has an exact demand requirement for each product that must be met. Shipping a unit of a given product from an origin to a destination incurs a route- and product-specific unit transportation cost, and shipment quantities may be fractional.

In addition to per-product supply limits at origins and per-product demand requirements at destinations, every origin–destination route has a shared bundle capacity that bounds the total quantity of all products combined shipped from that origin to that destination.

Determine how much of each product to ship from each origin to each destination so that all market demands are satisfied, no origin exceeds its product supply, no origin–destination route exceeds its combined flow limit, and total transportation cost is minimized.

Available input files (paths relative to working directory):
- data/locations.csv — one row per network location. Columns: location, type (origin or destination).
- data/products.csv — one row per product. Columns: product.
- data/supply.csv — one row per origin and product. Columns: origin, product, supply (maximum available units).
- data/demand.csv — one row per destination and product. Columns: destination, product, demand (required units).
- data/cost.csv — one row per origin, destination, and product. Columns: origin, destination, product, cost (shipping cost per unit).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_route_flow (maximum combined units across all products per origin–destination pair).
