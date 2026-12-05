Chess knights are to be placed on a square board of ordered rows and columns so that no two placed knights can attack each other in a single move. From any square (i, j), a knight threatens every target square (i', j') on the board whose row ordinal differs from ord(i) by h_offset and whose column ordinal differs from ord(j) by v_offset for one of the allowed relative knight moves; offsets that fall outside the board boundaries have no effect.

Using the tight pairwise conflict formulation, for every square and every allowed knight move whose target square lies within the board, at most one of the two squares may hold a knight. Decide which squares receive a knight to maximize the total number of non-attacking knights placed on the board.

Available input files (paths relative to working directory):
- data/board_lines.csv — ordered board row and column labels. Columns: index.
- data/knight_moves.csv — relative knight move offsets. Columns: move, h_offset, v_offset.
