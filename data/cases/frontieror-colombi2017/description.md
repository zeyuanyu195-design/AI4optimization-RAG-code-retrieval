A hauler plans a closed tour starting and ending at a `depot` node (`0`) on a strongly connected directed road network of `num_nodes` nodes (`0..|V|-1`) and `num_arcs` directed `arcs`. Each entry `[i, j, cost]` in `arcs` gives the traversal cost of directed arc `(i, j)` incurred every time it is traversed. A subset `profitable_arcs` of entries `[i, j, profit]` yields positive `profit` collected at most once, when the arc is served (which requires traversing `(i, j)` at least once).

Certain tail nodes of profitable arcs (`VI_nodes`) participate in pairwise incompatibilities of two kinds:
- `strong_incompatibilities` (`[i, j]`): tail nodes `i` and `j` cannot both be active (at least one must have zero served outgoing profitable arcs).
- `weak_incompatibilities` (`[i, j, penalty]`): tail nodes `i` and `j` may both have served outgoing profitable arcs only if the associated `penalty` cost is paid.

The tour must satisfy flow balance (equal incoming and outgoing traversals at every node) and depot connectivity (every served profitable arc must belong to a connected component of traversed arcs containing the `depot`). Maximize net profit: total profit of served profitable arcs minus total arc traversal costs minus total weak-incompatibility penalties paid.

Available input files:
- data/instance.json: `num_nodes`, `depot`, `num_arcs`, `num_profitable_arcs`, `num_VI_nodes`, `num_strong_incompatibilities`, `num_weak_incompatibilities`, `arcs` (list of `[i, j, cost]`), `profitable_arcs` (list of `[i, j, profit]`), `VI_nodes`, `strong_incompatibilities` (list of `[i, j]`), and `weak_incompatibilities` (list of `[i, j, penalty]`).
