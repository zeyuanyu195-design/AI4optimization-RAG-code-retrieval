Place queens on a square chessboard of given size so that the number of queens equals the board dimension and no two queens attack each other along any row, column, main diagonal, or anti-diagonal.

Each square of the chessboard is either occupied by a queen or left empty. Every row must contain exactly one queen, and every column must contain exactly one queen. In addition, every diagonal running from top-left to bottom-right and every anti-diagonal running from bottom-left to top-right (across all diagonal offsets from one corner to the opposite corner) may contain at most one queen.

Construct any valid placement of queens satisfying all row, column, and diagonal non-attacking conditions (a pure feasibility problem with zero objective cost).

Available input files (paths relative to working directory):
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains board_size (side length of the square chessboard and number of queens to place).
