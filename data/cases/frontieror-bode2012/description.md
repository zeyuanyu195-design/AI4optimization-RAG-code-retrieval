A service company operates a homogeneous fleet of `num_vehicles` vehicles, each with capacity `vehicle_capacity`, stationed at a single `depot` node in an undirected network `G = (V, E)`. Every edge `e` in `edges` connects two `endpoints`, has a deadheading traversal `cost`, and carries boolean flag `is_required`. Required edges (`is_required = true`) additionally specify positive `demand` and `service_cost`.

Every required edge must be serviced by exactly one vehicle, while any vehicle may deadhead (traverse without servicing) any required or non-required edge any nonnegative integer number of times. For each vehicle, total serviced demand cannot exceed `vehicle_capacity`, total edge traversals (servicing plus deadheading) incident to every node in `V` must be even so the traversed edges form closed walks, and every serviced edge of a vehicle must lie in a connected component of that vehicle's traversed edges containing the `depot`.

Minimize the sum of total service costs on required edges and total deadheading traversal costs across all vehicles.

Available input files:
- data/instance.json: `graph` (`num_nodes`, `num_edges`, `type`), `depot`, `fleet` (`num_vehicles`, `vehicle_capacity`, `type`), `num_required_edges`, `total_demand`, and `edges` (list of `{edge_id, endpoints, cost, is_required, demand, service_cost}`).
