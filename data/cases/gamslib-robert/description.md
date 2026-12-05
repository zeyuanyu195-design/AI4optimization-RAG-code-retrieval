A manufacturer plans product manufacturing and raw-material inventory over an ordered multi-period horizon consisting of active production periods followed by a terminal period. Each product manufactured and sold in an active period consumes specified quantities of raw materials per unit produced and earns a period-dependent expected unit profit. Combined production across all products in each active period cannot exceed a per-period maximum production limit.

At the start of the first period, the opening stock of each raw material is chosen up to its maximum initial stock limit. No additional raw material can be procured later: for every consecutive pair of periods, the next period's opening stock of each raw material equals the current period's opening stock minus the raw material consumed by active production in the current period. Opening stock held at the start of each active period incurs a per-unit storage cost, whereas remaining stock at the terminal period incurs no storage cost and earns a unit residual value. All production and stock quantities are nonnegative and continuous.

Determine the active-period production quantities and raw-material opening stocks across all horizon periods to maximize total expected profit (active-period sales profits minus active-period storage costs plus terminal residual stock value).

Available input files (paths relative to working directory):
- data/periods.csv — ordered horizon periods. Columns: period, is_active (1 for active production periods, 0 for the terminal period).
- data/products.csv — manufacturable products. Columns: product.
- data/raw_materials.csv — raw-material inventory attributes. Columns: material, max_initial_stock, storage_cost, residual_value.
- data/input_coefficients.csv — raw-material consumption per unit of product. Columns: material, product, coefficient.
- data/profits.csv — expected unit profit by product and active period. Columns: product, period, unit_profit.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_production.
