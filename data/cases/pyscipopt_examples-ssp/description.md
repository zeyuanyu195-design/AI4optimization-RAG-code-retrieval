An operations planner must select a maximum-cardinality subset of mutually compatible nodes from an undirected conflict graph. Each node represents a candidate item or activity, and each undirected edge connects two incompatible nodes that cannot both be selected simultaneously.

Every node may either be included in the selected set or excluded. For every conflict edge connecting two nodes, at most one of its two endpoint nodes may be chosen. Determine which nodes to select so as to maximize the total number of selected nodes without violating any pairwise incompatibility relation.

Available input files:
- data/nodes.csv — candidate nodes in the graph. Columns: node.
- data/edges.csv — undirected incompatibility edges between pairs of nodes. Columns: u, v.
