Consecutive positive integer digits from 1 up to the number of circles must be assigned one-to-one to a network of connected circles so that every digit is used exactly once and every circle receives exactly one digit.

Pairs of circles joined by an undirected link in the network are adjacent (the link relation is symmetric in both directions). Whenever two circles are adjacent, the absolute difference between the integer digits placed in them must be at least min_neighbor_diff (so adjacent circles may never contain consecutive digits). Binary orientation indicators on each directed pair of adjacent circles enforce this disjunctive separation via a big-M constant equal to (number of circles - 1 + min_neighbor_diff), while binary circle-to-ordinal assignment variables link each circle's integer digit to its selected ordinal value.

Find a valid digit placement across the circles minimizing the dummy objective given by the sum of all placed circle digits.

Available input files (paths relative to working directory):
- data/circles.csv — ordered circles, whose 1-based row position gives each ordinal digit 1..|C|. Columns: circle.
- data/edges.csv — undirected adjacency links between circles (symmetrized in both directions). Columns: circle1, circle2.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains min_neighbor_diff.
