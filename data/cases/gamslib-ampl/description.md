A hardware manufacturer produces several types of metal fasteners from stocked raw materials over an extended multi-period horizon consisting of active production periods followed by a terminal post-production period. No external raw-material deliveries occur during the horizon; instead, the beginning-of-period storage of each raw material in the first period may be set to any nonnegative amount up to its available initial stock limit.

In each active production period, the total quantity of all products manufactured combined cannot exceed a per-period maximum production capacity. Producing one unit of a product consumes fixed amounts of each raw material, so the beginning-of-period raw-material stock in the next period equals the beginning-of-period stock in the current period minus total raw-material consumption across all products manufactured in the current period. Raw-material stocks carried at the beginning of every active production period incur a per-unit storage cost, whereas leftover raw-material stocks at the beginning of the terminal period earn (or incur, if negative) a per-unit residual value. All production and storage levels are nonnegative continuous decisions.

Choose period production levels and beginning-of-period raw-material stocks to maximize total net profit (production profit minus active-period storage costs plus terminal-period residual value).

Available input files (paths relative to working directory):
- data/products.csv — one row per manufactured product. Columns: product.
- data/raw_materials.csv — raw-material stock limits, per-period storage costs, and terminal residual values. Columns: raw_material, initial_stock, storage_cost, residual_value.
- data/periods.csv — ordered extended horizon periods. Columns: period, is_production_period (1 for active production periods, 0 for the terminal period).
- data/material_inputs.csv — raw-material consumption per unit of product manufactured. Columns: raw_material, product, input_per_unit.
- data/unit_profits.csv — unit profit earned per product in each active production period. Columns: product, period, unit_profit.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_production.
