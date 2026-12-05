Sets
- N = {0, ..., n - 1}: nodes (`instance.json`: `problem_size.n`, `nodes[].id`)
- H: cluster indices h with disjoint node partition {C_h}_{h in H} (`clusters[].id`, `clusters[].node_ids`), where h(v) denotes the cluster containing v in N, and m = |H| (`problem_size.m`)
- E = {(i, j) : i, j in N, i < j, h(i) != h(j)}: undirected inter-cluster edges e
- delta(S) = {(i, j) in E : |{i, j} cap S| = 1} for S subseteq N, with delta(v) = delta({v})
- U subset H: proper cluster subsets containing anchor cluster h_0 with 2 <= |U| <= m - 2, inducing node set S_U = union_{h in U} C_h

Parameters (from `data/instance.json`)
- c_e: symmetric travel cost of edge e = (i, j) in E (`distance_matrix_upper_triangular.values[i * (2 * n - i - 1) // 2 + (j - i - 1)]`)

Variables
- x_e in {0, 1}, binary: 1 if inter-cluster edge e in E is selected in the tour, 0 otherwise
- y_v in {0, 1}, binary: 1 if node v in N is visited as its cluster representative, 0 otherwise

Objective
- Minimize total tour travel cost:
  min sum_{e in E} c_e * x_e

Constraints
- Node degree: sum_{e in delta(v)} x_e - 2 * y_v = 0, for all v in N
- Cluster selection (E-GTSP): sum_{v in C_h} y_v = 1, for all h in H
- Cluster degree: sum_{e in delta(C_h)} x_e = 2, for all h in H
- Fan inequalities: sum_{e in delta(C_h) cap delta(w)} x_e - y_w <= 0, for all h in H, w in N \ C_h
- Generalized subtour elimination (cluster cuts): sum_{e in delta(S_U)} x_e >= 2, for all U subset H with h_0 in U and 2 <= |U| <= m - 2
