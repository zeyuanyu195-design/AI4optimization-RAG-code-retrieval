A food manufacturer refines and blends raw oils over an ordered sequence of planning months to produce a single blended food product sold at a fixed selling price per ton. Each raw oil belongs to an oil category (such as vegetable or non-vegetable), and each category is processed on a separate refining line subject to a monthly refining capacity (in tons). Refining has no material loss and no separate processing cost, so the total tonnage of finished food produced in each month equals the total tonnage of raw oils refined and blended in that month.

In every month, each raw oil may be bought at its monthly purchase price per ton for immediate refining or storage in raw-oil inventory. Unrefined raw oils stored at the end of a month incur a fixed holding cost per ton per month; neither refined oils nor finished food can be stored. Every raw oil begins the first month with a fixed initial stock and must finish the final month at a required terminal stock target. Hardness blends linearly by weight, so the mass-weighted average hardness of the oils refined in each month must fall between prescribed minimum and maximum hardness limits.

In addition, monthly blending recipes must obey three operational rules:
- Minimum batch usage: if a raw oil is used at all in a given month, at least a specified minimum tonnage of that oil must be refined in that month (and zero tons if it is not selected).
- Ingredient count limit: at most a specified maximum number of distinct raw oils may be used in any single month.
- Logical ingredient dependencies: for each listed `(if_oil, then_oil)` pair, using `if_oil` in a given month requires also using `then_oil` in that same month.

Determine monthly oil purchases, refining quantities, raw-oil inventories, finished food output, and binary oil-usage decisions to maximize total sales revenue minus raw-oil purchase and storage costs over the horizon.

Available input files (paths relative to working directory):
- data/months.csv — ordered planning months from first to last. Columns: month.
- data/categories.csv — refining lines by oil category. Columns: category, refining_capacity (maximum tons refined per month).
- data/oils.csv — one row per raw oil. Columns: oil, category, hardness.
- data/oil_prices.csv — monthly purchase prices. Columns: month, oil, cost_per_ton (USD per ton purchased).
- data/dependencies.csv — logical recipe dependencies. Columns: if_oil, then_oil (using if_oil in a month requires using then_oil in that month).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains price (selling price per ton of finished food), init_store (initial raw-oil inventory per oil in tons), target_store (required terminal raw-oil inventory per oil in tons), min_hardness, max_hardness, holding_cost (USD per ton stored per month), min_consume (minimum tons refined when an oil is used in a month), max_ingredients (maximum number of distinct oils used per month).
