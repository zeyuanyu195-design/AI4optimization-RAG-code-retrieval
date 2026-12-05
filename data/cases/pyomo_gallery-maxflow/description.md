A municipal transit planner wants to determine the maximum number of passenger groups that can travel through a directed public transit network from a designated origin station to a designated residential destination district during evening peak hours. Intermediate stations act purely as transfer points: every passenger group entering an intermediate station must also depart from it. Each directed transit link has a nonnegative upper capacity limiting the flow it can carry, and route flows may take nonnegative continuous values.

Choose the nonnegative flow on every directed transit link so that no link exceeds its capacity, flow conservation holds at every intermediate transfer station, and the total flow arriving at the destination sink node is maximized.

Available input files (paths relative to working directory):
- data/nodes.csv — one row per transit node. Columns: node, role (source, sink, or transshipment).
- data/arcs.csv — one row per directed transit link. Columns: start_node, end_node, capacity (maximum flow across the link).
