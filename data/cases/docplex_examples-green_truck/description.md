A freight carrier operates a hub-and-spoke network linking regional spokes through transshipment hubs. Shipments specify an origin spoke, destination spoke, and integer demand volume, and may split across feasible two-leg spoke-hub-spoke triples (`origin != destination`) and truck types.

Each spoke has an earliest departure time (`min_dep_time`, minutes) and latest return time (`max_arr_time`, minutes). Each truck type has payload capacity, cost per mile, and speed (mph), and each hub-truck-type pair has a handling time (`load_time`, minutes). Every truck assigned to a spoke-hub route makes a round trip costing `2 * distance * cost_per_mile`. Departing spokes as early as possible and leaving hubs as late as possible gives:
- Earliest hub unloading completion time `E[s, h, t] = ceil(load_time[h, t] + min_dep_time[s] + 60 * distance[s, h] / miles_per_hour[t])`.
- Latest hub loading start time `L[s, h, t] = floor(max_arr_time[s] - load_time[h, t] - 60 * distance[s, h] / miles_per_hour[t])`.
A truck type is feasible on route `(s, h)` only if `E[s, h, t] < L[s, h, t]` (capped at `max_trucks`; otherwise fixed to zero).

Integer inbound and outbound volumes (bounded by `max_volume`) are decided per `(origin, hub, destination)` triple and truck type:
- On each route and truck type, inbound volume across all destinations cannot exceed assigned truck capacity.
- On each triple, total inbound volume across truck types equals total outbound volume across truck types.
- For each shipment, total inbound volume across connecting hubs and truck types equals `total_volume`.
- Hub timing availability: for each route `(s, h)` and truck type `t`, cumulative inbound volume destined for `s` via `h` over origins `o` and types `t1` with `E[o, h, t1] <= L[s, h, t]` is at least cumulative outbound volume destined for `s` via `h` over origins `o` and types `t2` with `L[o, h, t2] <= L[s, h, t]`.

Minimize total round-trip truck cost.

Available input files:
- data/parameters.csv (parameter, value: max_trucks, max_volume); data/hubs.csv (hub).
- data/spokes.csv (spoke, min_dep_time, max_arr_time); data/truck_types.csv (truck_type, capacity, cost_per_mile, miles_per_hour).
- data/load_times.csv (hub, truck_type, load_time); data/routes.csv (spoke, hub, distance); data/shipments.csv (origin, destination, total_volume).
