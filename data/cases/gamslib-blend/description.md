A metal manufacturer wishes to produce a target batch weight (in pounds) of a custom alloy at minimum purchase cost by blending commercially available market alloys. Each market alloy has a known purchase price per pound and a known percentage composition across the required constituent chemical elements. Purchase quantities of the market alloys may be fractional.

The finished alloy must contain an exact target percentage of every required constituent element, and the total weight purchased across all market alloys must equal the required batch weight. Decide how many pounds of each market alloy to purchase so that all elemental composition targets and the material balance are satisfied at minimum total cost.

Available input files (paths relative to working directory):
- data/alloys.csv — one row per market alloy. Columns: alloy, price (cost per pound).
- data/elements.csv — one row per required constituent element. Columns: element, required_pct (target percentage in the blended batch).
- data/composition.csv — one row per (element, alloy) pair. Columns: element, alloy, pct (percentage of element in alloy).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains total_blend_pounds.
