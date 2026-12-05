A warehouse cutting and packing operation must pack a collection of indivisible items of known widths into identical standard containers (bins) of uniform capacity. Each item must be assigned to a single container without splitting, and the sum of item widths placed inside any opened container cannot exceed the container capacity.

Determine how many containers to open and how to assign every item to an opened container so that no container capacity is exceeded and the total number of used containers is minimized.

Available input files (paths relative to working directory):
- data/items.csv — one row per item to be packed. Columns: item, size.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains bin_capacity.
