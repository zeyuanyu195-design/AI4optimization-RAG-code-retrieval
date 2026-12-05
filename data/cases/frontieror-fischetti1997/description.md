A traveler must form a minimum-cost closed tour across locations partitioned into clusters (the Symmetric Equality Generalized Traveling Salesman Problem, `E-GTSP`). A set of `n` nodes (`N = {0, ..., n - 1}`) is partitioned into `m` disjoint clusters `C_h` (`h in H`), covering all nodes. Every pair of nodes `(i, j)` with `0 <= i < j < n` in distinct clusters (`h(i) != h(j)`) defines an undirected inter-cluster edge `e = (i, j) in E` whose travel cost `c_e` is given in `distance_matrix_upper_triangular.values` at flat index `i * (2 * n - i - 1) // 2 + (j - i - 1)`. Intra-cluster links are excluded.

Exactly one node must be selected and visited in each of the `m` clusters. Each visited node has degree `2` in the selected edge set (and each unvisited node has degree `0`), each cluster boundary is crossed by exactly `2` tour edges, at most one edge connects any cluster `C_h` to an external node `w not in C_h` only when `w` is visited (fan inequalities), and every nontrivial partition of clusters is crossed by at least `2` tour edges so that the selected edges form a single connected cycle through the `m` cluster representatives.

Minimize the total travel cost of the selected inter-cluster edges.

Available input files:
- `data/instance.json`: `problem_size` (`n`, `m`, `num_edges`), `nodes` (list of `{id, x, y, cluster}`), `clusters` (list of `{id, node_ids, size}`), and `distance_matrix_upper_triangular` (`values`: flat upper-triangular list for `0 <= i < j < n` indexed at `i * (2 * n - i - 1) // 2 + (j - i - 1)`).
