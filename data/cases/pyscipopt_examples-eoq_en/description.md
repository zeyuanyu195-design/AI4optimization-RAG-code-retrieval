An inventory planner manages replenishment cycle times across multiple stocked items that share a joint warehouse order-weight capacity. Each item has a fixed setup cost per order, a unit holding cost per unit of time, a constant demand rate per unit of time, and a unit weight. If an item is replenished every T time units, its order quantity is its demand rate multiplied by T, its peak order weight is its unit weight times that order quantity, and its average total ordering-plus-holding cost per unit of time follows the convex Economic Order Quantity (EOQ) curve equal to setup cost divided by T plus half of unit holding cost times demand rate times T.

To optimize replenishment via linear programming, the cycle-time domain from the lower bound a_0 toward the upper bound a_K is discretized into K uniform grid points T_k = a_0 + ((a_K - a_0) / K) * k for k = 0, 1, ..., K - 1. Each item's cycle time and cost rate are expressed as a convex combination of the grid abscissas T_k and corresponding EOQ cost ordinates evaluated at T_k. Across all items, the sum of peak order weights cannot exceed the shared warehouse weight capacity.

Determine the nonnegative convex-combination weights, replenishment cycle times, and item cost rates that satisfy the shared order-weight capacity and minimize the sum of item cost rates.

Available input files (paths relative to working directory):
- data/items.csv — per-item inventory parameters. Columns: item, ordering_cost, holding_cost, demand, unit_weight.
- data/parameters.csv — scalar model parameters. Columns: parameter, value. Contains weight_capacity, cycle_time_lb, cycle_time_ub, num_breakpoints.
