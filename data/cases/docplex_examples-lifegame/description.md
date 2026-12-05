In Conway's Game of Life, cells on a square grid are either living or dead and evolve simultaneously based on the count of living neighbors among their Moore neighborhood offsets (`dx, dy` in `data/neighbors.csv`). Finding a maximum-density still life seeks a pattern on an interior `board_size` by `board_size` board surrounded by a one-cell dead border that remains completely unchanged from one generation to the next while maximizing the number of living cells.

Every cell on the outer border ring is fixed to be dead. For each interior cell `(i, j)` (`1 <= i, j <= board_size`), let `S[i, j]` be the sum of living states across its Moore neighbors:
- Survival without isolation: if `(i, j)` is living, `S[i, j]` must be at least `min_live_neighbors_alive`.
- Survival without overcrowding: if `(i, j)` is living, `S[i, j]` must be at most `max_live_neighbors_alive`.
- No birth at dead interior cells: if `(i, j)` is dead, `S[i, j]` cannot equal `birth_neighbors` (it must either stay at or below `birth_neighbors - 1` or be at least `birth_neighbors + 1`).
- No birth at dead border cells: along each extreme interior row and column (`1` and `board_size`), any three consecutive cells can contain at most `max_boundary_triple_alive` living cells so no adjacent dead border cell has `birth_neighbors` living neighbors.
- Symmetry breaking: with midpoint `m = ceil(board_size / 2)`, the total living count across interior rows `1..m` is at least the total across interior rows `m+1..board_size-1`, and the total living count across interior columns `1..m` is at least the total across interior columns `m+1..board_size-1`.

Determine which cells are living to maximize total living cells on the extended grid.

Available input files:
- data/parameters.csv — scalar game parameters. Columns: parameter, value (board_size, min_live_neighbors_alive, max_live_neighbors_alive, birth_neighbors, max_boundary_triple_alive).
- data/neighbors.csv — Moore neighborhood coordinate offsets. Columns: dx, dy.
