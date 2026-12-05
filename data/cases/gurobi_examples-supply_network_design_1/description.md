A distribution company ships a single bulk product from its factories to end customers either directly or via intermediate transshipment depots over a set of permitted shipping lanes. Each factory has a maximum production supply capacity (in tons), and each customer has a known demand (in tons) that must be satisfied exactly. Depots neither produce nor consume the product: total tonnage shipped into every depot must equal total tonnage shipped out of that depot, and total inflow through each depot cannot exceed its throughput capacity (in tons).

Only listed origin–destination shipping lanes are available, and each permitted lane incurs a known unit transportation cost per ton shipped. Shipment quantities are continuous.

Determine the tonnage shipped along each permitted lane so that all customer demands are met, factory supply and depot throughput limits are respected, flow is conserved at every depot, and total shipping cost is minimized.

Available input files (paths relative to working directory):
- data/factories.csv — one row per factory. Columns: factory, supply_tons (maximum production supply in tons).
- data/depots.csv — one row per transshipment depot. Columns: depot, throughput_tons (maximum throughput in tons).
- data/customers.csv — one row per customer. Columns: customer, demand_tons (required demand in tons).
- data/arcs.csv — permitted directed shipping lanes. Columns: source, destination, shipping_cost_per_ton (USD per ton shipped).
