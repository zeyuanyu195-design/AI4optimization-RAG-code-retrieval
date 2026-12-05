An industrial planner operates a set of production activities to meet minimum demand requirements across a catalog of output products at minimum total operating cost. Each activity can be operated at any nonnegative continuous level and incurs a fixed operating cost per unit of activity level.

Running one unit of an activity yields known nonnegative output quantities of the various products according to an input-output yield table. Choose the nonnegative operating level for every activity so that total output across all activities meets or exceeds the required demand for every product while minimizing total activity operating cost.

Available input files (paths relative to working directory):
- data/activities.csv — production activities and their cost per unit of operating level. Columns: activity, unit_cost.
- data/products.csv — output products and their minimum required demand. Columns: product, demand.
- data/io_coefficients.csv — units of each product yielded per unit level of each activity. Columns: product, activity, output_per_unit.
