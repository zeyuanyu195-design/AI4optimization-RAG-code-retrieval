Given an undirected graph with nonnegative node weights, real-valued edge costs, and a bisection capacity, partition all nodes into two disjoint clusters so that every node belongs to one cluster and the sum of node weights in each cluster does not exceed the bisection capacity. An edge is cut whenever its two endpoints belong to different clusters. Minimize the total cost of all cut edges.

To model cluster membership purely with edge-cut variables, the graph is augmented (if needed) with zero-cost star edges connecting reference node `0` to every other node `1..num_nodes-1`, so star edge `(0, j)` indicates whether node `j` lies in the cluster opposite node `0`, and triangle odd-cycle inequalities over all triangles of the augmented graph enforce cut consistency.

Available input files:
- `data/instance.json`: JSON object containing `num_nodes`, `num_edges`, `bisection_capacity_F`, `node_weights` (list of length `num_nodes`), `edges` (list of `[u, v]` 0-indexed node pairs of length `num_edges`), and `edge_weights` (list of corresponding edge costs of length `num_edges`).
