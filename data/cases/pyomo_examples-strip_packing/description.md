A manufacturing planner must pack an ordered set of rectangular items without rotation or overlap inside a rectangular strip of fixed width so as to minimize the total strip length used. Each rectangle has a given length along the horizontal strip axis and a given height along the vertical width axis.

The placement of each rectangle is represented by the coordinates of its top-left corner: its horizontal coordinate starts at or above zero and its right edge (horizontal coordinate plus rectangle length) must neither exceed the overall strip length variable nor exceed the prescribed strip-length upper bound; its vertical coordinate must be at least its own height and at most the strip width so that the entire rectangle lies within the strip boundaries.

For every unordered pair of distinct rectangles, at least one (and via exact disjunctive selection, exactly one) of four relative separation relations must hold: the first rectangle lies completely to the left of the second, completely to the right of the second, completely above the second, or completely below the second. Formulate this disjunctive two-dimensional strip-packing problem as a mixed-integer linear program using binary four-way separation indicators and tight big-M constraints to minimize total strip length.

Available input files (paths relative to working directory):
- data/rectangles.csv — ordered list of rectangles with vertical height and horizontal length. Columns: rectangle, height, length.
- data/parameters.csv — strip geometry parameters (strip_width and length_ub). Columns: parameter, value.
