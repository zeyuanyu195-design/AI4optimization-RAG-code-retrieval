Complete a square Sudoku grid partitioned into non-overlapping square sub-boxes using binary assignment indicators. Rows, columns, and candidate digit values each range from 1 up to the grid dimension.

Every cell of the grid must be assigned exactly one digit, and each digit must appear exactly once in every row, once in every column, and once in every square sub-box. A list of pre-filled starting clues fixes specific digits in designated (row, col) cells.

Find a feasible binary digit assignment satisfying all cell, row, column, box, and starting-clue equations (modeled as a pure feasibility problem with zero objective).

Available input files:
- data/clues.csv — pre-filled starting digits with columns: value, row, col (1-indexed).
- data/parameters.csv — scalar parameters with columns: parameter, value (contains grid_size and box_size).
