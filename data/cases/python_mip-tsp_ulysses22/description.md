A tour planner routes a traveler on a single closed Hamiltonian tour through an ordered set of Mediterranean geographical locations (beginning and ending at origin city `0`) so that every city is visited once and the total travel distance is minimized.

Pairwise integer geographical travel distances are given for all ordered pairs of distinct cities `(city_i, city_j)` (derived from degree-minute latitude and longitude coordinates using the standard spherical geographical distance formula).

For every ordered pair of distinct cities, a binary arc variable indicates whether the tour travels directly from `city_i` to `city_j`. Every city must have out-degree equal to one and in-degree equal to one. To eliminate disconnected subtours and guarantee a single connected tour across all `n` cities, origin city `0` dispatches `n - 1` units of a single connectivity commodity along outgoing arcs, each non-origin city absorbs one net unit of connectivity flow, no connectivity flow returns to city `0`, and connectivity flow on each directed arc is bounded above by `(n - 1)` on arcs leaving city `0` and by `(n - 2)` on arcs between non-origin cities when that arc is selected (and zero otherwise).

Determine the binary directed tour arcs and supporting connectivity flows that minimize total tour travel distance.

Available input files:
- data/cities.csv — ordered list of tour cities and degree-minute geographical coordinates. Columns: city, latitude_deg_min, longitude_deg_min.
- data/distances.csv — integer geographical travel distances between distinct ordered city pairs. Columns: city_i, city_j, distance.
