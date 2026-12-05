An automobile manufacturer evaluates the relative operational efficiency of a designated target franchised dealership garage against its peer network of franchised garages using constant-returns-to-scale Data Envelopment Analysis (DEA). Every garage consumes multiple measurable resource and market inputs (such as staffing, showroom space, local population categories, and model enquiries) and generates multiple measurable sales and profit outputs.

To evaluate the designated target garage (`is_target = 1`), nonnegative continuous multiplier weights must be chosen for each input metric and each output metric. Applying the Charnes-Cooper fractional linearization, the weighted sum of inputs of the target garage is fixed equal to a normalizing constant, while for every garage in the peer network (including the target garage itself) its weighted sum of outputs cannot exceed its weighted sum of inputs.

Determine nonnegative input and output multiplier weights that maximize the target garage's weighted sum of outputs (its relative efficiency score).

Available input files (paths relative to working directory):
- data/garages.csv — one row per franchised garage. Columns: garage, is_target (1 for the target garage under evaluation, 0 otherwise).
- data/metrics.csv — input and output performance metrics. Columns: metric, category ('input' or 'output').
- data/garage_data.csv — observed metric values for every garage. Columns: garage, metric, value.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains normalizing_constant.
