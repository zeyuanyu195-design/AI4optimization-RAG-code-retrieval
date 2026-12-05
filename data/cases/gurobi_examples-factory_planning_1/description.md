An engineering factory manufactures several products over an ordered multi-month planning horizon using multiple types of machines. Each machine type has a fixed number of installed units, and in specified months some machines of given types are taken offline for scheduled maintenance and cannot be used for production during that month. Every available machine provides a monthly pool of operating hours equal to the number of shifts per day multiplied by the hours per shift and the working days per month. Producing one unit of a product consumes a specified number of hours on each required machine type (and zero hours on machine types not required by that product), with no sequencing restrictions.

Each unit of a product sold generates a given unit profit contribution (selling price net of raw material cost), and monthly sales of each product cannot exceed its monthly market sales limit. Unsold production can be carried in end-of-month inventory up to a per-product storage capacity at a fixed holding cost per unit per month. Inventory is empty at the beginning of the first month, and at the end of the final month the stored quantity of every product must equal a prescribed terminal inventory target. Production, sales, and inventory quantities are continuous.

Determine monthly production, sales, and end-of-month inventory quantities for every product to maximize total profit contribution from sales minus total inventory holding cost over the planning horizon.

Available input files (paths relative to working directory):
- data/months.csv — ordered planning months from first to last. Columns: month.
- data/products.csv — one row per product. Columns: product, profit_per_unit (USD profit contribution per unit sold).
- data/machines.csv — one row per machine type. Columns: machine, installed (number of installed machines).
- data/machine_time.csv — nonzero processing requirements per machine type and product. Columns: machine, product, hours_per_unit (machine hours required per unit manufactured; unlisted pairs require zero hours).
- data/maintenance.csv — scheduled monthly maintenance outages. Columns: month, machine, machines_down (number of machines unavailable in that month; unlisted month–machine pairs have zero machines down).
- data/max_sales.csv — monthly market demand ceilings. Columns: month, product, max_sales (maximum units that can be sold).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains holding_cost (USD per unit stored per month), max_inventory (per-product monthly storage limit), store_target (required end-of-horizon inventory per product), shifts_per_day, hours_per_shift, working_days_per_month.
