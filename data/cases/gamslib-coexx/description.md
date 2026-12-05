Two equal-sized armies of queens — one white and one black — are to be placed on a square chessboard so that they peacefully coexist: no queen from one army may attack any queen from the opposing army. Two opposing queens attack each other whenever they share the same row, the same column, the same forward diagonal, or the same backward diagonal. Queens belonging to the same army do not attack or obstruct one another, and row/column separation automatically prevents two opposing queens from occupying the same square.

To formulate the non-attack condition tightly, binary line-ownership indicators are introduced for every row, every column, every interior forward diagonal, and every interior backward diagonal (corner diagonals of length one contain only a single square, which is already governed by its row and column). With board lines ordered from 1 to |I| and interior diagonals ordered from 1 to |S| = 2|I| − 3, the k-th interior diagonal has shift sh_s = ord(s) − |I| + 1:
- interior forward diagonal s consists of all squares (i, j) whose 1-based ordinals satisfy ord(j) − ord(i) = sh_s;
- interior backward diagonal s consists of all squares (i, j) whose 1-based ordinals satisfy ord(i) + ord(j) = |I| + 1 + sh_s.

Whenever a line indicator equals 1, white queens may occupy squares on that line while black queens are forbidden from it; whenever the indicator equals 0, black queens may occupy squares on that line while white queens are forbidden from it. In addition, certain squares are pre-assigned a queen of a specified army to break board symmetry.

Decide where to place the white and black queens so that both armies have the same number of queens, all pre-assigned queen placements and line-separation rules are respected, and the common size of the two armies is maximized.

Available input files (paths relative to working directory):
- data/board_lines.csv — ordered board row/column labels. Columns: index.
- data/diagonals.csv — ordered interior diagonal labels (count 2|I| − 3). Columns: diagonal.
- data/fixed_queens.csv — pre-assigned queen positions. Columns: army (white or black), row, col.
