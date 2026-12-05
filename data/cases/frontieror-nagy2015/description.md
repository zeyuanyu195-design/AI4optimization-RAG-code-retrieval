A logistics operator dispatches an unlimited fleet of identical vehicles with capacity `vehicle_capacity` from a single depot (`0`) to serve `num_customers` customers (`1, ..., n`). Each customer has both a `delivery_demand` originating at the depot and a `pickup_demand` to be returned to the depot; goods cannot be transferred directly between customers.

Deliveries and pickups are divisible across visits: a customer's delivery request and pickup request may be served on the same vehicle trip or on separate trips by different vehicles, provided each individual delivery request is fulfilled in a single visit and each individual pickup request is fulfilled in a single visit. Every active vehicle starts and ends at the depot, leaves the depot carrying only delivery goods, returns to the depot carrying only pickup goods, and never carries a combined delivery-plus-pickup load exceeding `vehicle_capacity` on any traversed leg. Symmetrically rounded Euclidean travel distances between the depot and customers are given in `distance_matrix` (co-located delivery and pickup visits at the same customer have zero distance between them).

Determine the vehicle routes and arc commodity loads that satisfy all delivery and pickup demands while minimizing total travel distance.

Available input files:
- data/instance.json: `num_customers`, `vehicle_capacity`, `depot` (`id`, `x`, `y`), `customers` (list of `{id, x, y, delivery_demand, pickup_demand}`), and `(num_customers + 1) x (num_customers + 1)` symmetric `distance_matrix` over `{0, 1, ..., num_customers}`.
