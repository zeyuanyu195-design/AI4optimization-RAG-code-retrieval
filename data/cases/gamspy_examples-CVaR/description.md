An asset manager constructs a single-period investment portfolio across a universe of financial indices evaluated over equally weighted discrete return scenarios. The total monetary holdings allocated across all assets (measured in monetary units rather than proportions, with no short selling) must equal the nominal investment budget, and the expected end-of-period portfolio value must reach at least the target portfolio gross return multiple of the budget.

For each asset and scenario, the gross payoff per monetary unit invested equals 1 plus the scenario return rate, and each scenario occurs with uniform probability equal to the reciprocal of the number of scenarios. An asset's expected gross payoff is the probability-weighted sum of its scenario gross payoffs. Across the asset universe, the minimum and maximum expected gross payoffs define the span of achievable expected returns; dividing this span by the configured number of frontier intervals yields the return step size, and the target gross return equals the minimum expected gross payoff plus the selected frontier step index multiplied by that step size.

Portfolio loss in each scenario is determined according to the configured loss flag mode: mode 1 measures shortfall of end-of-period portfolio value below the nominal budget; mode 2 measures shortfall below the scenario target benchmark index multiplied by the budget; and mode 3 measures shortfall below the portfolio's own expected end-of-period value. Using the linear Rockafellar-Uryasev representation at the specified confidence level alpha, a free Value-at-Risk threshold variable and nonnegative scenario excess-loss deviation variables bound the tail losses above Value-at-Risk.

Determine the nonnegative monetary allocation to each asset that minimizes Conditional Value-at-Risk (VaR plus expected excess loss divided by one minus alpha).

Available input files (paths relative to working directory):
- data/assets.csv — candidate financial index assets. Columns: asset.
- data/scenarios.csv — discrete historical return scenarios and benchmark gross return targets. Columns: scenario, target_index.
- data/asset_returns.csv — scenario return rates for each asset. Columns: asset, scenario, return_rate.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains budget, alpha, loss_flag, frontier_intervals, frontier_step.
