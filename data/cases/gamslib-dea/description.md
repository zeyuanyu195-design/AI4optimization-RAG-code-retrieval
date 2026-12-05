An organization evaluates the relative operational efficiency of a designated target depot against a peer group of depots using constant-returns-to-scale Data Envelopment Analysis (DEA). Each depot consumes multiple resource inputs and generates multiple service outputs, making single-ratio comparison inadequate.

To evaluate the designated target depot, continuous multiplier weights must be chosen for every input metric and every output metric. Each input weight must be at least the specified minimum input weight, and each output weight must be at least the specified minimum output weight. To linearize the fractional efficiency ratio, the weighted sum of inputs of the target depot is fixed equal to a normalizing constant. Under the chosen weights, no depot in the entire peer group (including the target depot itself) may have a weighted sum of outputs exceeding its weighted sum of inputs.

Determine the input and output weights that maximize the target depot's normalized efficiency score, measured by its weighted sum of outputs.

Available input files (paths relative to working directory):
- data/depots.csv — one row per organizational depot. Columns: depot, is_target (1 for the selected depot being evaluated, 0 otherwise).
- data/metrics.csv — input and output performance metrics. Columns: metric, category ('input' or 'output').
- data/depot_data.csv — observed input and output levels for each depot. Columns: depot, metric, value.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains input_weight_lb, output_weight_lb, normalizing_constant.
