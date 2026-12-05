A fleet of capacitated delivery vehicles routes shipments from a central depot to serve customer demands across an active subset of network nodes. Every node has planar coordinates used to compute pairwise Euclidean travel distances, and every non-depot customer node in the active set has a specified delivery demand. Only the active subset of nodes (including the depot) and the active subset of vehicles are operated.

Self-loop arcs are forbidden. Every active vehicle must depart from each depot node to an active customer node once, conserve flow at every active node (entering an active node as many times as it leaves), and carry a total customer demand across its traversed customer-arrival arcs not exceeding its vehicle capacity. Every active non-depot customer node must be entered exactly once across all active vehicles and predecessors.

To eliminate disconnected customer subtours, each active node carries a nonnegative continuous tour-order variable fixed to zero at depot nodes and bounded above by one less than the total number of network nodes in the superset; for every ordered pair of distinct active nodes, these tour-order variables satisfy Miller-Tucker-Zemlin sequencing inequalities linked to whether any active vehicle traverses the arc (relaxed when returning to a depot node). Determine the binary vehicle arc assignments and node order values to minimize total Euclidean distance traveled.

Available input files (paths relative to working directory):
- data/nodes.csv — network node superset with active subset flags, coordinates, and demands. Columns: node, is_depot, is_active, cx, cy, demand.
- data/vehicles.csv — vehicle fleet superset with active subset flags and capacities. Columns: vehicle, capacity, is_active.
