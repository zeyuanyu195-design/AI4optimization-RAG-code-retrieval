A firm plans weekly hiring, firing, on-the-job training, production, inventory storage, and backlogged demand across an ordered sequence of weekly periods to fulfill a commodity delivery schedule at minimum total cost.

In each period, commodity inventory carried from the immediately preceding period (zero before the first period) plus any exogenous initial stock inflow and current-period production, minus current-period demand and any prior-period unmet demand backlog (zero before the first period), plus current-period unmet demand backlog must equal ending inventory stored in that period. Similarly, the active workforce in each period equals the prior period's active workforce (zero before the first period) plus any exogenous initial workforce inflow and newly hired trainees, minus workers fired in that period.

Newly hired workers do not produce output during their hiring period and must be trained on the job: one experienced trainer can train up to trainer_capability new hires, so hiring h workers consumes h + h / trainer_capability workers from the active workforce. Each remaining productive worker can produce up to worker_productivity units in that period; equivalently, the active workforce must be at least production divided by worker_productivity plus (1 + 1 / trainer_capability) times new hires. All decision quantities are continuous and nonnegative.

Each stored unit at the end of a period incurs storage_cost dollars, each unit of unmet demand at the end of a period incurs unmet_demand_penalty dollars, and each active worker in a period costs weekly_wage plus that period's firing_salary surcharge (accounting for end-of-horizon severance). Minimize total cost across all periods.

Available input files (paths relative to working directory):
- data/periods.csv — ordered weekly periods. Columns: period, demand (units), initial_stock (units), initial_workers (workers), firing_salary (dollars per worker).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains worker_productivity, trainer_capability, weekly_wage, storage_cost, and unmet_demand_penalty.
