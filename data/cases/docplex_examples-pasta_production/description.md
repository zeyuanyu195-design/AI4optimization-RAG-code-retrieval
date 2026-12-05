A food manufacturer produces several varieties of pasta to satisfy customer demand using a combination of in-house manufacturing and external subcontracting. Each pasta product has a required customer demand, a unit in-house production cost, and a higher unit external production cost.

In-house production consumes limited company raw-material resources (such as flour and eggs): each unit of a pasta product manufactured in-house requires a specified amount of each resource, and total in-house consumption of any resource cannot exceed that resource's available capacity. External subcontracted production does not consume the company's internal resources and has no upper capacity limit. Production quantities may be fractional.

Determine the nonnegative in-house and external production quantities for each pasta variety so that total production of every variety meets or exceeds its customer demand without exceeding any internal resource capacity, at minimum total production and subcontracting cost.

Available input files (paths relative to working directory):
- data/products.csv — one row per pasta variety. Columns: product, demand, inside_cost, outside_cost.
- data/resources.csv — one row per internal raw-material resource. Columns: resource, capacity.
- data/consumptions.csv — one row per product–resource pair. Columns: product, resource, consumption.
