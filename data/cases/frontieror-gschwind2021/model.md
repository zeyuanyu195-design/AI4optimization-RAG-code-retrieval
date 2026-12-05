Sets
- `V`: vertices of undirected graph `G = (V, E)` (`data/instance.json: graph.vertices`), indexed by `i`.
- `E`: undirected edges (`graph.edges`).
- `S_all`: family of all nonempty vertex subsets `S subseteq V` such that `deg_{G[S]}(i) >= |S| - s` for all `i in S` (every vertex in `S` misses at most `s - 1` other vertices of `S`), and such that `G[S]` is connected whenever `connectivity_required` is `true`.

Parameters
- `s in Z_{>=1}`: `s`-plex parameter (`problem_settings.parameter_s`).
- `mode`: `"partitioning"` or `"covering"` (`problem_settings.decomposition_type`).
- `conn in {true, false}`: whether `G[S]` must be connected (`problem_settings.connectivity_required`).
- `a_{i,S} in {0, 1}`: `1` if vertex `i in V` belongs to feasible `s`-plex `S in S_all`, else `0`.

Variables
- `lambda_S in {0, 1}` (binary): `1` if relaxed clique `S in S_all` is selected in the decomposition, `0` otherwise.

Objective
- Minimize the number of selected `s`-plexes:
  `min sum_{S in S_all} lambda_S`

Constraints
- Vertex partitioning (if `mode == "partitioning"`):
  `sum_{S in S_all : i in S} lambda_S = 1`, for all `i in V`
- Vertex covering (if `mode == "covering"`):
  `sum_{S in S_all : i in S} lambda_S >= 1`, for all `i in V`
