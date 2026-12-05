A food manufacturer plans the monthly purchasing, storage, refining, and blending of raw oils over an ordered sequence of planning months. Raw oils belong to two categories—vegetable oils and non-vegetable oils—which are refined on separate production lines. Refined oils and the final blended product cannot be stored; all refined oil in a month is blended without weight loss and sold immediately at a fixed unit sales price.

Each raw oil begins the first month with a given initial stock in storage, and its ending stock at the close of the final month must equal that same stock level. Raw oil can be purchased in any month at month-specific unit purchase prices, and unrefined stock of each raw oil can be carried from the end of one month to the next up to a per-oil storage capacity, incurring a fixed per-ton storage cost at the end of every month (including the final month).

In every month:
- total vegetable oil refined and blended cannot exceed the vegetable refining line limit, and total non-vegetable oil refined and blended cannot exceed the non-vegetable refining line limit;
- the mass-weighted average hardness of the blended product (weighted by raw oil hardness values) must lie between the minimum and maximum hardness bounds;
- at most a given maximum number of distinct raw oils may be used in the monthly blend;
- if a raw oil is used in a month, at least a minimum batch tonnage of that oil must be blended (and zero may be used when its binary usage indicator is off);
- if any vegetable oil is used in a month's blend, every oil flagged with required_with_vegetable = 1 must also be used in that month's blend.

Determine monthly purchases, ending inventories, refining quantities, binary oil-usage decisions, and blended output to maximize total profit (blended product sales revenue minus raw oil purchase costs and monthly raw oil storage costs).

Available input files (paths relative to working directory):
- data/months.csv — planning months in chronological order. Columns: month.
- data/oils.csv — one row per raw oil. Columns: oil, category (vegetable or non_vegetable), hardness, initial_final_stock, required_with_vegetable (1 if required whenever any vegetable oil is blended, 0 otherwise).
- data/oil_costs.csv — raw oil unit purchase cost by month. Columns: month, oil, cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_storage, max_use_vegetable, max_use_non_vegetable, min_use_per_oil, max_oils_in_blend, sales_price, storage_cost, min_hardness, max_hardness.
