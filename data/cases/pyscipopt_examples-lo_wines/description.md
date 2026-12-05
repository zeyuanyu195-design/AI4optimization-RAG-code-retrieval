A winery produces commercial wine blends by mixing stocks of pure single-varietal grape wines. Each pure-grape wine variety is available in a limited stock quantity, and producing one unit of a given wine blend consumes specified amounts of each pure-grape variety according to fixed blending recipes. Each unit of a wine blend sold generates a known unit profit, and production quantities of each blend may be fractional and nonnegative.

Determine the nonnegative production quantity of each wine blend so that total consumption of every pure-grape wine variety stays within its available inventory while maximizing total profit across all blends.

Available input files (paths relative to working directory):
- data/grapes.csv — one row per pure-grape wine variety. Columns: grape, inventory.
- data/blends.csv — one row per commercial wine blend. Columns: blend, profit.
- data/grape_usage.csv — recipe consumption per pure-grape variety and wine blend pair. Columns: grape, blend, usage.
