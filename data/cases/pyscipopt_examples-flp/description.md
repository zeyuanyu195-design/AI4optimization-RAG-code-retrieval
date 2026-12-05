A distribution planner must select which candidate facilities to open and how much product to ship from each opened facility to a set of regional customer demand points. Each customer has a known demand that must be satisfied in full, and shipments from multiple opened facilities may be split continuously to serve a customer.

Opening a candidate facility incurs a site-specific fixed operating cost and provides a finite supply capacity; an unopened facility cannot ship any quantity. Shipping each unit of product from a facility to a customer incurs a pair-specific unit transportation cost, and the total quantity shipped out of any opened facility cannot exceed its capacity.

Determine which facilities to open and the shipment quantities from each facility to each customer so that all customer demands and facility capacity limits are respected at minimum combined fixed facility and transportation cost.

Available input files (paths relative to working directory):
- data/customers.csv — customer demand points. Columns: customer, demand.
- data/facilities.csv — candidate facilities with supply capacities and fixed opening costs. Columns: facility, capacity, fixed_cost.
- data/shipping_costs.csv — unit transportation cost for each customer–facility pair. Columns: customer, facility, unit_cost.
