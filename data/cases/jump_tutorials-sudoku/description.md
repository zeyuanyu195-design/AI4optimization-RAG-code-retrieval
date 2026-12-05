Complete a partially filled square Sudoku grid of given size partitioned into non-overlapping square sub-grids. Each cell of the grid must be assigned exactly one integer digit from 1 up to the grid size so that:

- Every cell contains a single digit.
- Every row contains each digit exactly once.
- Every column contains each digit exactly once.
- Every square sub-grid contains each digit exactly once.
- Every cell that already has a nonzero clue in the input grid retains that pre-assigned digit.

Construct the valid digit assignment for all cells of the grid (a pure feasibility problem with zero objective cost).

Available input files (paths relative to working directory):
- data/grid.csv — one row per cell of the puzzle grid. Columns: row, col, given_digit (pre-assigned digit in 1..grid_size, or 0 if the cell is initially blank).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains grid_size (number of rows, columns, and distinct digits) and subgrid_size (side length of each square sub-grid).
