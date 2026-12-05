Chess queens are to be placed on a square chessboard of ordered ranks (rows) and files (columns) so that no two queens attack one another along any rank, file, forward diagonal, or backward diagonal.

Every rank must contain exactly one queen, and every file must contain exactly one queen. Across all interior forward diagonals of length at least two (each defined by a constant shift between column ordinal and row ordinal) and all interior backward diagonals of length at least two (each defined by a constant sum of row ordinal and column ordinal), at most one square on each diagonal may be occupied by a queen.

Determine which squares are occupied by queens so as to maximize the total number of non-attacking queens placed on the board.

Available input files (paths relative to working directory):
- data/board_lines.csv — ordered chessboard rank and file labels (1-based position gives ord(i) in 1..|I|). Columns: index.
