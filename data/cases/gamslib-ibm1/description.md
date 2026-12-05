An aluminum alloy smelter blends locally available scrap metal bins together with commercial aluminum and silicon feedstocks to cast a single alloy ingot of a required total weight (in pounds).

Each blending material has a unit purchase cost (in dollars per pound), a minimum required usage (in pounds), and an optional available inventory limit (in pounds, or unlimited when left blank). Each material contains known mass proportions of tracked chemical elements (with any remaining fraction consisting of untracked trace constituents). The total mass of blended materials must equal the target ingot weight exactly, and the total mass of each tracked chemical element contributed across all blended materials must lie within that element's minimum and optional maximum specification bounds (in pounds) for the finished ingot. Blending quantities and element masses are continuous decisions.

Determine the weight of each material to blend so that the target ingot weight and all chemical element specifications are satisfied at minimum total material cost.

Available input files (paths relative to working directory):
- data/materials.csv — candidate scrap bins and pure feedstocks. Columns: material, min_use (lb), inventory (lb, blank if unlimited), cost (dollars per lb).
- data/elements.csv — tracked chemical elements and specification bounds for the ingot. Columns: element, min_spec (lb), max_spec (lb, blank if unbounded above).
- data/composition.csv — mass fraction of each element in each material. Columns: element, material, proportion.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains ingot_weight (lb).
