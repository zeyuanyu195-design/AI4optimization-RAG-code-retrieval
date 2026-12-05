White and black balls (encoded as 0 and 1) are placed one per cell inside a three-dimensional grid cube whose side coordinates along each axis are indexed by an ordered set of coordinate labels X. Exactly floor(|X|^3 / 2) cells of the cube must contain black balls (value 1), with the remaining cells containing white balls (value 0).

A straight line through the cube spans |X| cells obtained as a parameter k runs over 1, …, |X|, where each of the three axes independently stays fixed at a coordinate label in X, steps forward along X (increasing direction), or steps backward along X (decreasing direction), with at least one axis varying. To enumerate every undirected line exactly once without reversing duplicates, each line is identified by a triple (s_1, s_2, s_3) over X ∪ D (where D contains the increasing and decreasing directions) belonging to one of three geometric classes:
- axis-aligned lines with one increasing direction and two fixed coordinates: (incr, y, z), (x, incr, z), or (x, y, incr);
- planar diagonals with one fixed coordinate, one increasing direction, and one direction d ∈ D: (incr, d, z), (x, incr, d), or (d, y, incr);
- space diagonals across all three axes: (incr, d_1, d_2) for d_1, d_2 ∈ D.

A line is monochromatic if all |X| cells along it have the same color (either all black, sum equal to |X|, or all white, sum equal to 0), enforced via lower and upper signed line-bound inequalities on a nonnegative line indicator variable. Arrange the balls in the cube so that the total number of monochromatic lines is minimized.

Available input files (paths relative to working directory):
- data/coordinates.csv — ordered coordinate labels along each axis of the cube. Columns: label.
- data/directions.csv — traversal directions (first row increasing, second row decreasing). Columns: direction.
- data/bounds.csv — monochromatic line-detection inequality signs and right-hand-side offsets. Columns: bound, sign, rhs.
