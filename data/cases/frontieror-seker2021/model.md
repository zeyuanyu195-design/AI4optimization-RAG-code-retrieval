Sets
- V = {0, ..., n - 1}: graph vertices (`instance.json`: `graph.num_vertices`)
- E: undirected conflict edges (i, j) (`graph.edges`)
- H = {0, ..., P - 1}: cluster indices p with disjoint vertex partition {V_p}_{p in H} (`partition.num_clusters`, `partition.clusters[p]`)
- K = {0, ..., P - 1}: candidate colors k (at most P colors needed)

Parameters (from `data/instance.json`)
- n = |V|: total number of vertices (`graph.num_vertices`)
- P = |H| = |K|: number of clusters and candidate colors (`partition.num_clusters`)

Variables
- y_k in {0, 1}, binary: 1 if color k in K is used, 0 otherwise
- w_{i,k} in {0, 1}, binary: 1 if vertex i in V is selected and assigned color k in K, 0 otherwise

Objective
- Minimize the total number of colors used:
  min sum_{k in K} y_k

Constraints
- Color activation linking: w_{i,k} - y_k <= 0, for all i in V, k in K
- Adjacent vertex color conflict: w_{i,k} + w_{j,k} <= 1, for all (i, j) in E, k in K
- One colored representative per cluster: sum_{i in V_p} sum_{k in K} w_{i,k} = 1, for all p in H
- Color symmetry breaking: y_k - y_{k - 1} <= 0, for all k in K \ {0}
