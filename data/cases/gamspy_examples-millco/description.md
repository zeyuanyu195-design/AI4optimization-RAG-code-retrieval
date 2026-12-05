A lumber company operates wood mills and plans new logging sites to supply them. Each logging site harvests a fixed number of truckloads of lumber per day that must be shipped out, and each wood mill requires a fixed daily demand of truckloads to be delivered. Hauling cost for each truckload routed from a logging site to a wood mill equals a constant hauling rate per mile multiplied by the site-to-mill distance in miles. Shipment quantities are modeled as nonnegative continuous flows.

Determine the daily truckload shipments from each logging site to each wood mill so that every logging site ships its full daily supply and every mill receives its exact daily demand at minimum total hauling cost.

Available input files:
- data/sites.csv — logging sites and daily harvest supply in truckloads. Columns: site, supply.
- data/mills.csv — wood mills and daily lumber demand in truckloads. Columns: mill, demand.
- data/distances.csv — one-way road distances in miles between logging sites and mills. Columns: site, mill, distance.
- data/parameters.csv — scalar parameters. Columns: parameter, value (contains cost_per_haul).
