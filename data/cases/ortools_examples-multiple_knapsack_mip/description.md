A planner selects items from a candidate set and packs them into a fixed collection of capacity-limited bins to maximize the total value of packed items. Each item has a given weight and value and may be placed in at most one bin (items cannot be split, and an item may remain unpacked). Each bin has an individual weight capacity, and the total weight of items placed inside any bin cannot exceed that bin's capacity.

Decide which items to pack into each bin so that no item is assigned to more than one bin, every bin respects its weight capacity, and the total value of all packed items is maximized.

Available input files:
- data/items.csv — one row per item with its weight and value. Columns: item, weight, value.
- data/bins.csv — one row per bin with its weight capacity. Columns: bin, capacity.
