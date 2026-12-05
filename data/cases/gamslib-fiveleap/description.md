A generalized chess leaper moves across a rectangular board of rows and columns. A move from one square to another is legal whenever the sum of squared differences between their ordinal row positions and ordinal column positions equals a specified squared step length.

Find a closed Hamiltonian tour of legal moves that visits every square on the board exactly once and can return to the starting square in a single legal move. Every square must have exactly one outgoing legal move and exactly one incoming legal move selected. To eliminate disconnected subtours, each square is assigned a nonnegative continuous move-order value: the designated starting square has its move-order value fixed to the starting move number, and for every legal move whose destination is not a starting square, selecting that move forces the destination square's move-order value to exceed the origin square's move-order value by at least one unit (with big-M equal to the total number of squares on the board when the move is not selected).

Minimize the total number of selected legal moves in the closed tour.

Available input files (paths relative to working directory):
- data/rows.csv — board rows in order. Columns: row.
- data/columns.csv — board columns in order. Columns: col.
- data/start_square.csv — designated starting square(s) of the tour. Columns: row, col.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains squared_move_length and start_move_number.
