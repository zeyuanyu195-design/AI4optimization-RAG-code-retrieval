A distribution planner coordinates shipments of multiple commodities from capacitated production facilities to customers. Each facility can only produce and ship a designated subset of commodities, and total shipments across all producible commodities leaving a facility cannot exceed that facility's overall output capacity. Each commodity has a unit shipping weight, and each customer-facility pair has a base transport rate; the unit shipping cost for sending a commodity from an eligible facility to a customer equals the customer-facility base transport rate multiplied by the commodity's unit weight. Each demanded customer-commodity pair listed in the demand table must receive its exact demand quantity from eligible facilities.

Determine the nonnegative shipment quantities on all eligible customer-facility-commodity triples so that every listed customer-commodity demand is satisfied exactly and no facility exceeds its total capacity, while minimizing total transportation cost.

Available input files (paths relative to working directory):
- data/demands.csv — customer demand requirements defining customers I and demanded commodities K. Columns: customer, commodity, demand.
- data/facilities.csv — production facilities and their total output capacities. Columns: facility, capacity.
- data/commodities.csv — catalog of commodities and their unit shipping weights. Columns: commodity, weight.
- data/facility_products.csv — eligible facility-commodity production pairs. Columns: facility, commodity.
- data/shipping_costs.csv — base transport rate between each customer and facility. Columns: customer, facility, base_cost.
