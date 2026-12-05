A manufacturing company produces several hardware products across an ordered sequence of planning periods using multiple machines. Each machine can operate in either normal or overtime mode, and only eligible machine–product pairs can be run.

For each eligible machine–product pair, the machine hours required per unit equal the base machine hours per unit plus a period–mode machine-hour adjustment, except where an explicit override specifies the exact hours per unit for a given period, mode, product, and machine. Similarly, the unit production cost equals the base production cost plus a period–mode cost adjustment. Total machine hours available in each period, mode, and machine equal the machine's base mode hours plus the period's availability adjustment, and total machine hours used by products on that machine in that period and mode cannot exceed availability.

In each period and for each product, total production across all modes and eligible machines plus inventory carried over from the immediately preceding period (with zero initial inventory before the first period) must equal units sold plus ending inventory stored in that period. Sales of each product in each period must be at least the period's demand (additional units may be sold at the period's selling price), and ending inventory cannot exceed the product's storage capacity, incurring a per-unit storage cost. Production, inventory, and sales quantities are continuous and nonnegative.

Determine production, storage, and sales quantities to maximize total profit (total sales revenue minus total production and storage costs).

Available input files (paths relative to working directory):
- data/periods.csv — ordered planning periods. Columns: period, availability_add (hours).
- data/modes.csv — production modes. Columns: mode.
- data/machines.csv — machines. Columns: machine.
- data/products.csv — products, unit storage cost, and storage capacity. Columns: product, storage_cost, storage_capacity.
- data/machine_products.csv — eligible machine–product pairs. Columns: machine, product, base_hours_per_unit, base_cost.
- data/period_modes.csv — period–mode additive adjustments. Columns: period, mode, mh_add, cost_add.
- data/machine_availability.csv — base available hours by machine and mode. Columns: machine, mode, base_hours.
- data/machine_hour_overrides.csv — explicit unit machine-hour overrides. Columns: period, mode, product, machine, hours_per_unit.
- data/period_products.csv — selling prices and minimum demands by period and product. Columns: period, product, selling_price, demand.
