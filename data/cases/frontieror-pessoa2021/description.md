A delivery company dispatches a fixed fleet of `num_vehicles` identical vehicles, each with capacity `vehicle_capacity`, from a single depot (`0`) to serve `num_customers` customers (`1, ..., n`) on a complete directed network with arc costs given by `distance_matrix`.

Customer demands are subject to cardinality-constrained uncertainty: each customer `i` has a known `nominal_demand` and a maximum upward `demand_deviation`, and an integer uncertainty budget `Gamma` caps the total fractional upward deviation across all customers in any realized scenario. Consequently, the worst-case realized demand of any route equals the sum of nominal demands along the route plus at most `Gamma` largest demand deviations among the customers on that route.

Design `num_vehicles` simple routes starting and ending at the depot so that every customer is visited on exactly one route, every route's worst-case realized demand under budget `Gamma` does not exceed `vehicle_capacity`, and total arc transportation cost is minimized.

Available input files:
- data/instance.json: `num_customers`, `num_vehicles`, `vehicle_capacity`, `uncertainty_set` (`Gamma`), `depot` (`id`, `x`, `y`), `customers` (list of `{id, x, y, nominal_demand, demand_deviation}`), and `(num_customers + 1) x (num_customers + 1)` `distance_matrix` over `{0, 1, ..., num_customers}`.
