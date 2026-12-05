Given an undirected graph `G = (V, E)` whose vertices `V = {0, ..., n - 1}` are partitioned into `P` nonempty disjoint clusters `V_0, ..., V_{P - 1}` (`H = {0, ..., P - 1}`), the Selective Graph Coloring Problem (`SEL-COL`) selects one representative vertex from every cluster and assigns colors from a palette `K = {0, ..., P - 1}` (since at most `P` colors can be required across `P` selected vertices).

Exactly one vertex must be selected and assigned a single color in each cluster `V_p`. Whenever vertex `i` is assigned color `k`, color `k` must be marked active (`w_{i,k} <= y_k`). No two adjacent selected vertices `(i, j) in E` may receive the same color (`w_{i,k} + w_{j,k} <= 1` for every edge and color). To break color-index symmetry, colors are activated consecutively from index `0` (`y_k <= y_{k - 1}` for `k >= 1`).

Minimize the total number of active colors used to properly color the induced subgraph on the selected cluster representatives.

Available input files:
- `data/instance.json`: `graph` (`num_vertices`, `num_edges`, `edges`: list of `[i, j]` endpoint pairs), `partition` (`num_clusters`, `clusters`: list of `P` vertex-ID lists `V_p`), and `parameters`.
