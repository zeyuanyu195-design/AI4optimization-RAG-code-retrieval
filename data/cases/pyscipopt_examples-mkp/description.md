A planner selects a subset of indivisible candidate items to pack into a multi-constrained knapsack. Each candidate item yields a known reward value if selected and consumes a specified resource weight along each knapsack resource dimension. Every resource dimension has a strict capacity limit that total consumption by selected items cannot exceed, and each item may be chosen at most once.

Determine which items to select so that capacity limits across all resource dimensions are respected while maximizing the total value of selected items.

Available input files (paths relative to working directory):
- data/items.csv — candidate items and their reward values. Columns: item, value.
- data/dimensions.csv — knapsack resource dimensions and their capacity limits. Columns: dimension, capacity.
- data/weights.csv — resource consumption of each item along each dimension. Columns: dimension, item, weight.
