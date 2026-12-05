A canning company ships cases of goods from canning plants to regional markets so that total shipments from each plant do not exceed its supply capacity and total deliveries to each market meet at least its demand requirement. Shipment quantities on every plant-to-market route are continuous and non-negative.

Each route may be served either by a per-case parcel carrier or by a flat-fee chartered truck carrying any volume up to plant capacity. Under parcel service, the route cost (in thousands of dollars) equals the shipment volume multiplied by a unit parcel rate derived as freight dollars per case per thousand miles times route distance (in thousands of miles) divided by one thousand. Under chartered truck service, the route incurs a flat fee (in thousands of dollars) equal to a base charter fee plus a per-thousand-mile charter rate multiplied by route distance, regardless of shipment size. Because the shipper selects whichever mode is cheaper on each route, the effective route cost equals the pointwise minimum of the parcel cost and the flat charter fee, creating economies of scale that reward consolidating volume onto chartered routes. Minimize the total shipping cost across all routes (in thousands of dollars).

Available input files:
- data/plants.csv — canning plants and supply capacities in cases. Columns: plant, capacity.
- data/markets.csv — regional markets and demand requirements in cases. Columns: market, demand.
- data/distances.csv — plant-to-market route distances in thousands of miles. Columns: plant, market, distance_thousand_miles.
- data/parameters.csv — scalar rate parameters. Columns: parameter, value (freight_per_case_per_thousand_miles, charter_base_fee, charter_rate_per_thousand_miles).
