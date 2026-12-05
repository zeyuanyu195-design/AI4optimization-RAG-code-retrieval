A food manufacturer refines and blends raw oils over an ordered sequence of planning months to produce a single blended food product sold at a fixed selling price per ton. Each raw oil belongs to an oil category (such as vegetable or non-vegetable), and each category is processed on its own dedicated refining line subject to a monthly refining capacity (in tons). Refining incurs no material loss and no separate processing cost, so the total tonnage of blended food produced in each month equals the total tonnage of raw oils refined and blended in that month.

In every month, each raw oil can be purchased at its month-specific purchase price per ton for immediate refining or storage in raw-oil inventory. Unrefined raw oils carried at the end of a month incur a fixed holding cost per ton per month; neither refined oils nor the finished food product can be stored. Every raw oil starts the horizon with a given initial inventory before the first month and must end the final month at a required target inventory. Finally, hardness blends linearly by weight: in each month, the mass-weighted average hardness of the raw oils refined into the product must lie between prescribed minimum and maximum hardness bounds. All purchase, refining, production, and storage quantities are continuous.

Determine monthly raw-oil purchases, refining consumption, end-of-month raw-oil inventories, and finished food output to maximize total sales revenue minus raw-oil purchase and storage costs over the planning horizon.

Available input files (paths relative to working directory):
- data/months.csv — ordered planning months from first to last. Columns: month.
- data/categories.csv — refining lines by oil category. Columns: category, refining_capacity (maximum tons refined per month).
- data/oils.csv — one row per raw oil. Columns: oil, category, hardness.
- data/oil_prices.csv — monthly purchase prices. Columns: month, oil, cost_per_ton (USD per ton purchased).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains price (selling price per ton of finished food), init_store (initial raw-oil inventory per oil in tons), target_store (required terminal raw-oil inventory per oil in tons), min_hardness, max_hardness, holding_cost (USD per ton of raw oil stored per month).
