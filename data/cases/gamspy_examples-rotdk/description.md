A telecommunications planner schedules modular capacity expansions at a single network location across an ordered multi-period horizon under uncertain demand growth represented by equally likely demand scenarios.

Modular expansion components of several types are available, where each component type provides a fixed capacity increment per unit installed and incurs a fixed per-unit capital cost. In each period, nonnegative integer numbers of modules of each component type may be installed, and installed capacity is cumulative without retirement: installed capacity in the first period equals the capacity added in that period, and installed capacity in each subsequent period equals the prior period's installed capacity plus the capacity added in the current period. Capital expenditure incurred in ordered period k (with 1-based ordinal 1, 2, …) is discounted by raising a constant per-period discount base to the power k minus 1.

Each scenario specifies a period-by-period demand increment, so cumulative demand in period t under scenario s equals the sum of scenario s's demand increments from the first period up through period t. For every scenario, a single nonnegative maximum capacity shortage variable covers capacity shortfalls across the entire horizon: in every period and scenario, installed capacity in that period plus the scenario's maximum shortage must be at least cumulative demand in that period and scenario.

Expected maximum shortage across equally likely scenarios is penalized by a shortage penalty weight divided by the number of scenarios. Determine the integer modular expansion schedule, cumulative capacities, and scenario maximum shortages that minimize discounted expansion cost plus expected maximum shortage penalty.

Available input files:
- data/scenarios.csv — demand uncertainty scenarios. Columns: scenario.
- data/periods.csv — ordered planning periods. Columns: period.
- data/components.csv — modular component types, capacity sizes, and unit purchase costs. Columns: component, capacity_size, capacity_cost.
- data/demand_increments.csv — period demand increments per scenario. Columns: scenario, period, increment.
- data/parameters.csv — scalar parameters. Columns: parameter, value (discount_base, shortage_penalty).
