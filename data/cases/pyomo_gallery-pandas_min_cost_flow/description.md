A shipment has to be routed through a small directed network. Each node has a flow imbalance: a negative imbalance means the node injects that much flow into the network (a supply point), a positive imbalance means the node must absorb that much flow (a demand point), and zero means pure transshipment. At every node, total inflow minus total outflow must equal the node's imbalance. Each arc carries a non-negative amount of flow at a given cost per unit. Some arcs also have an upper and/or lower limit on the flow they may carry; in the arc table a value of -1 for a limit means that the arc has no such limit.

Decide how much flow to send along each arc so that all node imbalances are met and all arc limits are respected, at minimum total routing cost.

Available input files (paths relative to working directory):
- data/nodes.csv — one row per node. Columns: node, imbalance (inflow minus outflow required at the node).
- data/arcs.csv — one row per directed arc. Columns: start, end, cost (per unit of flow), upper_bound (maximum flow, -1 = unbounded), lower_bound (minimum flow, -1 = no explicit lower limit).
