A company produces a single good in several factories and plans production month by month over a one-year horizon. In each month, each factory is either running or shut. A running factory incurs a fixed monthly cost and must produce a whole number of units between its minimum and maximum production level for that month; each unit produced costs a factory- and month-specific variable cost. A shut factory produces nothing and incurs no fixed cost. Production limits and costs differ by factory and month (a factory may even be unavailable in some month, indicated by zero limits).

In every month, total production plus any unmet demand must equal that month's demand. Unmet demand is allowed so that the plan is always feasible, but every unit of unmet demand is charged a large penalty per unit.

Decide, for each month and factory, whether the factory runs and how much it produces, so as to minimize total fixed running costs plus variable production costs plus unmet-demand penalties over the year.

Available input files (paths relative to working directory):
- data/factories.csv — one row per factory and month. Columns: factory, month, min_production, max_production (units when running), fixed_cost (cost of running in that month), variable_cost (cost per unit produced).
- data/demand.csv — one row per month. Columns: month, demand (units).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains unmet_demand_penalty_per_unit.
