A directed flow network connects a designated source node to a designated sink node through a set of intermediate nodes. Every ordered pair of nodes has a nonnegative arc capacity (zero when no usable arc exists from the first node to the second), and flow along each ordered pair is continuous and nonnegative.

Flow cannot exceed the capacity of any ordered node pair. At every intermediate node (every node other than the source node and the sink node), flow conservation holds: total outgoing flow leaving the node must equal total incoming flow entering the node.

Determine the nonnegative flow on every ordered pair of nodes so as to maximize the total flow leaving the source node toward the sink node while respecting all arc capacities and intermediate flow-conservation balances.

Available input files (paths relative to working directory):
- data/capacities.csv — one row per ordered pair of nodes in the directed network. Columns: from_node, to_node, capacity (maximum permissible flow; 0 indicates no capacity on that directed pair).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains source_node and sink_node.
