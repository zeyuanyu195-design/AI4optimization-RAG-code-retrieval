Sets
- V: vertices of the undirected graph (data/nodes.csv: node)
- E \subset V \times V: undirected conflict edges (data/edges.csv: node_u, node_v)
- \mathcal{K} = \{0, 1, \dots, K - 1\}: candidate color indices, where K = \text{max\_colors} (data/parameters.csv)

Parameters
- K: upper bound on the number of available colors (data/parameters.csv: max_colors)

Variables
- x_{ik} \in \{0, 1\}, binary: 1 if vertex i is assigned color k, \forall i \in V,\; k \in \mathcal{K}
- y_k \in \{0, 1\}, binary: 1 if color k is used by at least one vertex, \forall k \in \mathcal{K}

Objective
- \min \sum_{k \in \mathcal{K}} y_k

Constraints
- Single color per vertex: \sum_{k \in \mathcal{K}} x_{ik} = 1, \forall i \in V
- Adjacent conflict and color activation: x_{ik} + x_{jk} \le y_k, \forall (i, j) \in E,\; \forall k \in \mathcal{K}
- Symmetry-breaking color ordering: y_k \ge y_{k+1}, \forall k \in \{0, \dots, K - 2\}
