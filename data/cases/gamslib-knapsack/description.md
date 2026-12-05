A planner must choose a subset of indivisible candidate items to pack into a single knapsack with a fixed maximum weight capacity. Each candidate item has a known utility (profit) and weight, and each item may either be selected once or left behind.

Select a subset of items whose combined weight does not exceed the knapsack's weight capacity so as to maximize the total utility of the selected items.

Available input files (paths relative to working directory):
- data/items.csv — candidate items with their utilities and weights. Columns: item, profit, weight.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains capacity.
