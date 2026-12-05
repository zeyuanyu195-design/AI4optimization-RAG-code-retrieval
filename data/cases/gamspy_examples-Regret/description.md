An investment manager allocates a nominal monetary budget across a universe of regional equity market indices without short selling over a discrete set of equally likely historical scenarios in order to minimize expected benchmark shortfall (regret) subject to a target expected portfolio value.

Each asset has a known periodic net return in each scenario, so one monetary unit invested in an asset yields a final gross value factor of one plus its scenario return. Every scenario occurs with uniform probability equal to the reciprocal of the scenario count. Using these uniform probabilities, each asset's expected gross value factor is the probability-weighted average of its scenario gross value factors across all scenarios.

Across the investable asset universe, the minimum and maximum single-asset expected gross value factors define an efficient-frontier grid partitioned into a specified number of equal return steps; the required portfolio gross return factor is set to the minimum single-asset expected factor plus a designated step index times the step size. Total monetary holdings across all assets must equal the nominal budget, and the expected final portfolio value must be at least the required portfolio gross return factor multiplied by the budget.

Each scenario also specifies a benchmark gross return factor. In every scenario, portfolio regret is nonnegative and must be at least the scenario benchmark target value (the scenario benchmark factor multiplied by the budget) minus the realized portfolio final value in that scenario. Determine the nonnegative monetary asset holdings and scenario regret values that minimize probability-weighted expected regret.

Available input files:
- data/assets.csv — investable equity market indices. Columns: asset.
- data/scenarios.csv — historical return scenarios and scenario benchmark gross return factors. Columns: scenario, target_index.
- data/asset_returns.csv — periodic net return of each asset in each scenario. Columns: asset, scenario, asset_return.
- data/parameters.csv — scalar parameters. Columns: parameter, value (budget, num_frontier_steps, frontier_step).
