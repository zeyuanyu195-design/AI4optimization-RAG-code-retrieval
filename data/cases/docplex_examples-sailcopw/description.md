A sailboat manufacturer plans how many boats to produce and hold in inventory over a finite sequence of periods so that known customer demands are met in every period at minimum total production and inventory holding cost.

An initial inventory of boats is on hand at period zero before the first demand period. In each active period, newly produced boats plus inventory carried from the previous period must equal current-period demand plus ending inventory carried to the next period. Ending inventory in every active period incurs a constant holding cost per boat per period. Production and inventory quantities are nonnegative continuous values.

Production cost in each period follows a two-slope convex piecewise-linear cost function of the number of boats produced in that period: zero production costs zero, each boat produced up to the regular per-period production capacity costs the regular unit cost, and each additional boat produced above that capacity costs a higher extra unit cost.

Determine per-period boat production and ending inventories across the horizon to satisfy all demands while minimizing the sum of piecewise-linear production costs and inventory holding costs.

Available input files:
- data/demands.csv — customer demand for boats in each active period. Columns: period, demand.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains regular_cost, capacity, extra_cost, initial_inventory, and inventory_cost.
