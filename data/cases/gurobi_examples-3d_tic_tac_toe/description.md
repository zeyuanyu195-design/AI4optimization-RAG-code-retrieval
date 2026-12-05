Two players alternate placing X's and O's on a cubical three-dimensional tic-tac-toe grid of side length board_size until every cell of the grid is filled. Because X moves first, a specified total number of cells (num_x) contain an X and the remaining cells contain an O.

A winning line is any straight sequence of board_size cells aligned along one of the three grid axes, along a face diagonal within any slice parallel to a coordinate plane, or along one of the main space diagonals of the cube. A line counts as completed whenever all cells on that line hold X or all cells on that line hold O; a line is incomplete only if it contains at least one X and at least one O.

Arrange the X's and O's across the grid cells to minimize the total number of completed monochromatic lines and diagonals.

Available input files (paths relative to working directory):
- data/parameters.csv — scalar board parameters. Columns: parameter, value. Contains board_size (grid side length) and num_x (required total number of X symbols placed on the board).
