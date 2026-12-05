An airline assigns aircraft of several types to passenger routes in the first stage of a two-stage stochastic program before route demands are realized. Each aircraft type has a limited fleet availability and can serve only compatible routes. Assigning one aircraft of a type to a compatible route incurs a fixed operating cost (in thousands of dollars) and supplies a fixed passenger capacity (in hundreds of passengers). First-stage aircraft assignments and allocated route capacities are continuous and nonnegative.

Passenger demand on each route follows an independent discrete probability distribution over route-specific demand states (measured in hundreds of passengers). In the extensive-form joint-scenario formulation, the scenario set enumerates the full Cartesian product of positive-probability demand states across all routes, where each joint scenario has probability equal to the product of its constituent route-state probabilities. In every joint scenario and on every route, route demand minus bumped (unserved) passenger units cannot exceed the first-stage passenger capacity allocated to that route, and every hundred bumped passengers on a route incurs a route-specific revenue-loss penalty (in thousands of dollars).

Determine the first-stage aircraft assignments, route capacities, and scenario-specific bumped passenger quantities across all joint scenarios to minimize fleet operating cost plus probability-weighted expected bumping cost.

Available input files (paths relative to working directory):
- data/aircraft.csv — aircraft fleet availability. Columns: aircraft_type, available.
- data/routes.csv — passenger routes and bumping penalties. Columns: route, bumping_cost_per_unit (thousand dollars per hundred passengers bumped).
- data/aircraft_routes.csv — compatible (aircraft_type, route) pairs. Columns: aircraft_type, route, cost_per_aircraft (thousand dollars), passenger_capacity (hundreds of passengers).
- data/demand_distributions.csv — independent marginal demand states per route. Columns: route, state, demand (hundreds of passengers), probability.
