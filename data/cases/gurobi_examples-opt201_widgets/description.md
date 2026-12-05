A manufacturing company produces widgets across several production facilities and ships them directly to regional distribution hubs to satisfy local demand forecasts at minimum transportation cost. Each facility `p` has a maximum production capacity `max_production` and must also produce at least a fixed fraction `min_prod_fraction` of its maximum capacity over the planning period. Each distribution hub `d` requires total incoming shipments of at least its forecast `demand`. Shipping one widget from facility `p` to hub `d` incurs unit transportation cost `cost`.

To avoid impractical tiny deliveries, every facility-to-hub lane is subject to a minimum positive shipment lot size `min_shipment`: if any widgets are shipped from facility `p` to hub `d`, the shipment quantity must be at least `min_shipment` units, whereas otherwise the shipment on that lane must be zero. Using a binary lane-skipping indicator `z[p,d]` for each pair `(p, d)`, this semi-continuous condition is enforced via `x[p,d] <= max_production[p] * (1 - z[p,d])` and `x[p,d] + min_shipment * z[p,d] >= min_shipment`.

Determine the non-negative shipment quantities and binary lane indicators across all facility-hub pairs to minimize total transportation cost.

Available input files (paths relative to working directory):
- data/facilities.csv — production facilities and upper output limits. Columns: production, max_production.
- data/hubs.csv — distribution hubs and demand requirements. Columns: distribution, demand.
- data/cost.csv — unit shipping cost for every facility-hub lane. Columns: production, distribution, cost.
- data/parameters.csv — scalar parameters (parameter, value): min_prod_fraction, min_shipment.
