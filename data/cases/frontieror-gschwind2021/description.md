Given an undirected graph `G = (V, E)`, decompose the vertex set `V` into the minimum number of relaxed cliques of type `s`-plex. A nonempty vertex subset `S subseteq V` is an `s`-plex if every vertex `i in S` has degree at least `|S| - s` in the induced subgraph `G[S]` — equivalently, each member of `S` has at most `s - 1` non-neighbors among the other vertices in `S` (reducing to a standard clique when `s = 1`, and always admitting singleton subsets).

Problem settings specify the integer parameter `s`, whether the decomposition mode is `"partitioning"` or `"covering"`, and whether induced connectivity is required. When connectivity is required, the induced subgraph `G[S]` of every eligible `s`-plex `S` must also be connected. Under `"partitioning"`, every vertex in `V` must belong to exactly one selected group; under `"covering"`, every vertex in `V` must belong to at least one selected group. Decide which feasible (and, if required, connected) `s`-plex subsets to select so as to minimize the total number of selected groups.

Available input files:
- `data/instance.json`: JSON object containing:
  - `graph`: dict with `vertices` (list of vertex IDs) and `edges` (list of `[u, v]` undirected edge pairs).
  - `problem_settings`: dict with `relaxed_clique_type` (`"s-plex"`), `parameter_s` (integer `s >= 1`), `decomposition_type` (`"partitioning"` or `"covering"`), and `connectivity_required` (boolean).
