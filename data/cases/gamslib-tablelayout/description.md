In automated document formatting, a rectangular table of rows and columns must be laid out within a given maximum page width so as to minimize the total table height. Each table cell contains text that can be broken across lines in several candidate ways; each candidate text configuration for a cell specifies a required rectangle width and rectangle height.

In the row-height selection formulation, every row chooses one height from the candidate heights appearing in that row that are feasible for every cell in the row (meaning each cell in that row has at least one candidate configuration whose height does not exceed the chosen row height). When a row selects a feasible height, each cell in that row adopts the minimum width among its candidate configurations whose height is at most the chosen row height. Every column's width must be at least the width of every cell in that column, and the sum of all column widths cannot exceed the available page width.

Select a feasible height for each row and determine the resulting cell widths and column widths to minimize the sum of row heights across the table.

Available input files (paths relative to working directory):
- data/configurations.csv — candidate text-wrapping dimensions per table cell. Columns: row, col, width, height.
- data/parameters.csv — scalar layout parameters. Columns: parameter, value. Contains page_width.
