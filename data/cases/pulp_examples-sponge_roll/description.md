A manufacturer cuts standard large stock sponge rolls into smaller finished sponge rolls of requested lengths using a predefined catalog of feasible cutting patterns. Each cutting pattern specifies how many finished rolls of each length are produced from one standard stock roll, and cutting one stock roll under any pattern incurs a fixed cost per stock roll used.

Each finished roll length has a minimum customer order quantity that must be met, and the number of stock rolls cut according to each pattern must be a nonnegative integer.

Determine how many stock rolls to cut using each pattern so that the demand for every finished roll length is satisfied at minimum total stock-roll production cost.

Available input files:
- data/demands.csv — ordered finished roll lengths with columns: roll_length, demand.
- data/patterns.csv — cutting pattern yields with columns: roll_length, pattern, yield_count.
- data/parameters.csv — scalar parameters with columns: parameter, value (contains stock_roll_cost).
