An airline allocates its fleet across passenger routes before realizing uncertain route demands. Each aircraft type has a limited number of aircraft available and can operate only a compatible subset of routes. Assigning one aircraft of a given type to a compatible route incurs a fixed operating cost (in thousands of dollars) and provides a fixed passenger capacity (measured in hundreds of passengers) over the planning period. Aircraft assignments may be fractional.

On each route, passenger demand is modeled by a discrete probability distribution over route-specific demand states, with demand also measured in hundreds of passengers. Once the fleet is assigned and a demand state occurs on a route, the number of boarded passenger units cannot exceed the total capacity provided by the aircraft assigned to that route, and the boarded passenger units plus bumped (unserved) passenger units must equal the route's demand in that state. Every unit (hundred passengers) bumped on a route incurs a route-specific lost-revenue penalty (in thousands of dollars per hundred passengers bumped), weighted by the probability of that demand state.

Decide the continuous aircraft assignments to compatible routes, together with the boarded and bumped passenger quantities in each route demand state, to minimize total expected cost (operating cost plus expected bumping penalty, in thousands of dollars).

Available input files (paths relative to working directory):
- data/aircraft.csv — one row per aircraft type. Columns: aircraft_type, available.
- data/routes.csv — one row per route. Columns: route, bumping_cost_per_unit (thousand dollars per hundred passengers bumped).
- data/aircraft_routes.csv — one row per compatible (aircraft_type, route) pair. Columns: aircraft_type, route, cost_per_aircraft (thousand dollars), passenger_capacity (hundreds of passengers).
- data/demand_scenarios.csv — one row per route demand state. Columns: route, state, demand (hundreds of passengers), probability.
