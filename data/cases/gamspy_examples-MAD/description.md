An investor allocates a nominal investment budget across a universe of international financial index assets using historical scenario returns to minimize portfolio Mean Absolute Deviation (MAD) subject to achieving a target expected gross portfolio return.

For each asset and each historical scenario, the observed periodic net return rate is given, so one monetary unit invested in an asset yields a gross scenario value equal to one plus its net return rate. All scenarios are equally probable with probability equal to the reciprocal of the total number of scenarios. Using these uniform scenario probabilities, each asset has an expected gross value per unit invested equal to the average of its gross scenario values across all scenarios.

Let the minimum and maximum single-asset expected gross values across the asset universe define the return range, which is divided into a fixed number of equal frontier steps. The required portfolio target gross return per unit of budget equals the minimum single-asset expected gross value plus a specified number of frontier steps times the step size.

Short selling is not allowed: each asset receives a nonnegative monetary allocation, and the sum of monetary allocations across all assets must equal the nominal budget. The portfolio's expected terminal value must be at least the target gross return multiplied by the budget. For every scenario, the portfolio's absolute deviation is bounded below by both the positive deviation (realized scenario portfolio value minus expected portfolio value) and the negative deviation (expected portfolio value minus realized scenario portfolio value). Minimize the probability-weighted sum of scenario absolute deviations.

Available input files:
- data/assets.csv — candidate index assets. Columns: asset.
- data/scenarios.csv — historical return scenarios. Columns: scenario.
- data/asset_returns.csv — periodic net return rates by asset and scenario. Columns: asset, scenario, return_rate.
- data/parameters.csv — scalar parameters. Columns: parameter, value (budget, frontier_divisions, frontier_step).
