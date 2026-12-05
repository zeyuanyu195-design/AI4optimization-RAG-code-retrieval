A power utility must schedule its thermal generating units to meet electricity demand over one representative day. The day is divided into consecutive demand blocks of different lengths, each with a required power demand (in thousands of MW); the block sequence repeats every day, so the block that follows the last block of the day is the first block of the next day.

Three types of generating units are available, each with a limited number of identical units. In every block the utility decides how many units of each type are switched on (a whole number, at most the number of units of that type) and how much power each type produces in total. A unit that is on must run between its minimum and maximum output level, so the total output of a type lies between its per-unit minimum and maximum output times the number of units switched on.

In every block, total generation must cover the demand. In addition, for spinning reserve, the total maximum output of all switched-on units must be at least a given reserve factor times the block demand, so that a sudden load increase can be handled without starting new units.

Costs (in pounds) consist of:
- a fixed running cost per hour for each switched-on unit while it runs at minimum output (charged for the whole block duration),
- an extra cost per MW per hour for output above the minimum level (outputs are in thousands of MW, so convert to MW),
- a start-up cost each time a unit is started; the number of start-ups of a type at the beginning of a block is at least the increase in its number of running units compared with the previous block (cyclically).

Decide the number of running units, start-ups and output of each generator type in each block so that demand and reserve requirements are met at minimum total daily cost.

Available input files (paths relative to working directory):
- data/demand_blocks.csv — one row per demand block, in chronological order. Columns: block, demand_thousand_mw, duration_hours.
- data/generator_types.csv — one row per generator type. Columns: generator_type, min_output_thousand_mw, max_output_thousand_mw (per unit), cost_at_min_per_hour (per unit), extra_cost_per_mw_hour, startup_cost (per start-up), units_available.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains spinning_reserve_factor.
