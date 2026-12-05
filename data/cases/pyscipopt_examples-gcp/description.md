A network planner must assign discrete frequency channels (colors) from a bounded pool of candidate channels to the nodes of an undirected conflict graph. Every node must receive one channel, and any two nodes joined by an undirected conflict edge are forbidden from sharing the same channel.

A candidate channel is counted as active whenever at least one node is assigned to it. Determine a valid channel assignment across all nodes that respects every pairwise conflict edge and minimizes the total number of distinct active channels used.

Available input files (paths relative to working directory):
- data/nodes.csv — list of graph vertices requiring channel assignment. Columns: node.
- data/edges.csv — undirected conflict edges between pairs of adjacent vertices. Columns: node_u, node_v.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_colors (upper bound on candidate channels).
