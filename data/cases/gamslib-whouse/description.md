A warehouse manager trades and stores a single commodity over a sequence of ordered quarters. Each quarter has a known market price per unit (used both for purchasing and for selling the commodity in that quarter) and a specified exogenous initial stock inflow entering the warehouse in that quarter (nonzero in the first quarter).

In every quarter, the ending stock stored in the warehouse equals the prior quarter's ending stock (zero before the first quarter) plus units bought minus units sold plus that quarter's initial stock inflow. Ending stock stored in any quarter cannot exceed the warehouse's stocking capacity and incurs a uniform per-unit quarterly storage cost. Buying, selling, and stored stock quantities are nonnegative and continuous.

Decide how many units to buy, sell, and hold in storage in each quarter to minimize total net cost (purchase expenditure minus sales revenue plus quarterly storage cost).

Available input files (paths relative to working directory):
- data/quarters.csv — ordered quarterly price and initial stock inflow. Columns: quarter, price, initial_stock.
- data/parameters.csv — scalar warehouse parameters. Columns: parameter, value. Contains storage_cost and storage_capacity.
