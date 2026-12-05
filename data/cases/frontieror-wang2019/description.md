A freight carrier operates a service network represented as a directed graph `(N, A)` of terminal `nodes` and directed service `arcs`. A set of `commodities` must be routed through the network, where each commodity `k` has a known `origin` terminal, `destination` terminal, and `demand` quantity to be shipped in full. Shipping one unit of any commodity along arc `(i, j)` incurs unit `flow_cost`.

The carrier simultaneously assigns vehicles from an unlimited heterogeneous fleet of `fleet_types` to the directed arcs. Deploying one vehicle of fleet type `f` on an arc provides `capacity` units of freight space on that arc and incurs `fixed_cost`.

Three operational conditions govern the design and routing plan:
1. Commodity flow conservation: at every terminal `i` and for every commodity `k`, total outgoing flow minus total incoming flow equals `+demand` if `i` is `k`'s origin, `-demand` if `i` is `k`'s destination, and `0` otherwise.
2. Fleet design balance: at every terminal `i` and for every fleet type `f`, the integer number of vehicles of type `f` departing `i` equals the integer number of vehicles of type `f` arriving at `i`, ensuring fleet circulation.
3. Arc capacity linking: on every directed arc `(i, j)`, total flow summed across all commodities cannot exceed the combined capacity of all vehicles assigned to `(i, j)`.

Minimize the sum of total commodity flow costs and total fixed vehicle deployment costs across all arcs.

Available input files:
- data/instance.json: `num_nodes`, `num_arcs`, `num_commodities`, `num_fleet_types`, `nodes` (list of terminal IDs), `arcs` (list of `{id, from, to, flow_cost}`), `commodities` (list of `{id, origin, destination, demand}`), and `fleet_types` (list of `{id, capacity, fixed_cost}`).
