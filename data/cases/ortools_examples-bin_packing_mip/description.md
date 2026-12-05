A warehouse operator packs a collection of weighted items into identical candidate bins of uniform weight capacity. Every item must be placed in exactly one bin, and items cannot be split across multiple bins. A candidate bin is marked as used if any item is placed into it, and the total weight of items assigned to a used bin cannot exceed the uniform bin capacity (an unused bin holds zero weight).

Determine which candidate bins to open and how to assign every item to an opened bin so that the total number of bins used is minimized.

Available input files:
- data/items.csv — one row per item with its weight. Columns: item, weight.
- data/bins.csv — one row per candidate bin. Columns: bin.
- data/parameters.csv — scalar parameters. Columns: parameter, value (contains bin_capacity).
