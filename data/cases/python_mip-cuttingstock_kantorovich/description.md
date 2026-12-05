A cutting shop cuts standardized raw stock bars of uniform length into smaller requested item lengths so as to satisfy customer demands for every item type while minimizing the number of stock bars used.

Up to a given maximum number of candidate stock bars (`max_bars`) are indexed sequentially starting from zero, and each used stock bar provides a total cuttable length equal to `bar_length`. Each requested item type has a known piece size and minimum integer demand quantity.

For each item type and candidate stock bar, a nonnegative integer decision variable specifies how many pieces of that item type are cut from that bar, while a binary indicator specifies whether that stock bar is used. Total pieces cut across all candidate bars must meet or exceed the demand of every item type. On each candidate bar, total cut length across all item types cannot exceed `bar_length` if the bar is used (and must be zero otherwise). In addition, candidate stock bars are ordered monotonically so that bar `j` can only be used if bar `j - 1` is also used, eliminating permutation symmetry among identical stock bars.

Determine which stock bars to use and how many pieces of each item type to cut from each bar to minimize the total number of stock bars used.

Available input files:
- data/items.csv — requested item piece sizes and demands. Columns: item, size, demand.
- data/parameters.csv — scalar stock parameters. Columns: parameter, value. Contains max_bars and bar_length.
