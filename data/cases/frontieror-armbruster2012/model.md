Sets
- V = {0, ..., num_nodes - 1}: graph nodes, with central star reference node 0 (data/instance.json: num_nodes).
- E_0: original undirected edges {i, j} with i < j (data/instance.json: edges).
- E = E_0 union {{0, j} : j in {1, ..., num_nodes - 1}}: star-augmented edge set with canonical ordering i < j.
- T_tri = {(a, b, c) in V^3 : a < b < c and {a, b}, {b, c}, {a, c} in E}: all triangles in the augmented graph (V, E).

Parameters
- f_i >= 0: weight of node i in V (node_weights[i]).
- w_ij: cost of edge {i, j} in E, equal to the input edge cost for {i, j} in E_0 and 0 for added star edges {0, j} not in E_0 (edge_weights).
- F: maximum allowed total node weight in either cluster (bisection_capacity_F).

Variables
- y_ij in {0, 1}: 1 if edge {i, j} in E lies in the cut (endpoints in opposite clusters), 0 otherwise, for all {i, j} in E (i < j).

Objective
- Minimize total cost of cut edges:
  min sum_{{i,j} in E} w_ij * y_ij

Constraints
- Capacity of cluster separated from node 0:
  sum_{j=1..num_nodes-1} f_j * y_{0,j} <= F
- Capacity of cluster containing node 0:
  f_0 + sum_{j=1..num_nodes-1} f_j * (1 - y_{0,j}) <= F
- Triangle odd-cycle inequalities (|D| = 1 and |D| = 3):
  y_ab - y_ac - y_bc <= 0, for all (a, b, c) in T_tri
  y_ac - y_ab - y_bc <= 0, for all (a, b, c) in T_tri
  y_bc - y_ab - y_ac <= 0, for all (a, b, c) in T_tri
  y_ab + y_ac + y_bc <= 2, for all (a, b, c) in T_tri
