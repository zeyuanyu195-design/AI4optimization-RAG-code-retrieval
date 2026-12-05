A planner must locate a fixed number of service facilities among a set of planar node locations so as to minimize the worst-case Euclidean travel distance between any customer node and its assigned open facility. Every node acts both as a customer requiring service and as a candidate site where a facility may be opened.

Exactly the prescribed number of facilities must be opened across the candidate sites. Each customer node must be assigned to exactly one site, and a customer can only be assigned to a site if a facility is opened there. The travel distance between customer i and facility site j equals the Euclidean distance between their two-dimensional coordinates in the plane.

Determine which candidate sites to open, how to assign every customer node to an open facility, and the resulting maximum customer-to-facility travel distance so that this maximum service distance is minimized.

Available input files:
- data/nodes.csv — planar coordinates of the nodes serving as both customers and candidate facility sites. Columns: node, x, y.
- data/parameters.csv — scalar model parameters. Columns: parameter, value. Contains num_facilities.
