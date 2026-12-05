A courier service must route a single vehicle across a set of regional locations on a closed directed tour. Starting from the first location in the ordered node list, the vehicle must visit every other location once and return to its starting location, forming a single connected Hamiltonian cycle with no disconnected subtours.

Direct travel is permitted between any two distinct locations, and travel costs are asymmetric: traversing the directed link from location i to location j can have a different cost than traveling in the opposite direction from j to i. Self-loops from a location to itself cannot be used in the tour.

Determine which directed inter-location links to include in the tour so that every location is entered once and exited once, all locations are connected in one closed route, and the total directed travel cost is minimized.

Available input files (paths relative to working directory):
- data/nodes.csv — ordered list of locations on the route, with the first row denoting the origin location. Columns: node.
- data/arc_costs.csv — directed travel cost matrix across location pairs. Columns: from_node, to_node, cost.
