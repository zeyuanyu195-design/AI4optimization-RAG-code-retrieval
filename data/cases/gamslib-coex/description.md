Two armies of chess queens — one black and one white — are to be placed on a square chessboard whose rows and columns are indexed by an ordered set of board coordinates. The two armies peacefully coexist when no black queen and white queen can attack (or share a square with) each other. Specifically, a black queen at coordinates (i, j) and a white queen at coordinates (i', j') conflict whenever they occupy the same row (ord(i) = ord(i')), the same column (ord(j) = ord(j')), or the same diagonal (|ord(i) − ord(i')| = |ord(j) − ord(j')|), where ord(·) denotes the 1-based position in the ordered coordinate list. Queens belonging to the same army do not conflict with one another.

Both armies are required to contain the exact same total number of queens. Determine which squares are occupied by black queens and which squares are occupied by white queens so that no opposing pair of queens conflicts and the common size of the two armies is maximized.

Available input files (paths relative to working directory):
- data/board_indices.csv — ordered row and column coordinate labels of the square chessboard. Columns: index.
