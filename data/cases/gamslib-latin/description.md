Construct a collection of Latin squares over a common grid of rows and columns using a shared set of symbol values, such that no two squares place the same symbol value in the same grid cell.

A Latin square assigns exactly one symbol value to every cell of the grid so that each symbol value appears exactly once in every row and exactly once in every column. Across the collection of squares, any given symbol value may appear at most once in any given (row, column) cell. In addition, certain cells in specific squares are pre-assigned to fixed symbol values to anchor the arrangement.

Decide which symbol value to place in each cell of each square so that all cell-assignment, row-uniqueness, column-uniqueness, cross-square cellwise distinctness, and fixed-cell requirements are satisfied, while minimizing the total number of symbol-to-cell assignments across all squares.

Available input files (paths relative to working directory):
- data/squares.csv — one row per square to construct. Columns: square.
- data/rows.csv — one row per grid row. Columns: row.
- data/columns.csv — one row per grid column. Columns: column.
- data/values.csv — one row per allowed symbol value. Columns: value.
- data/fixed_cells.csv — pre-assigned cell entries. Columns: square, value, row, column.
