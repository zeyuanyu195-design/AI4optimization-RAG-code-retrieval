A portfolio manager allocates a fixed monetary budget across a universe of regional equity market indices over a discrete set of equally likely historical return scenarios to maximize expected upside outperformance relative to a target market benchmark while bounding expected downside shortfall.

Each asset has a known periodic rate of return in each scenario, so one monetary unit invested in that asset grows to a gross return factor of one plus its scenario return. Each scenario also specifies a target benchmark gross return factor, and every scenario carries an equal probability equal to the reciprocal of the total number of scenarios.

Holdings are expressed in monetary units rather than weights. Each asset position may be long or short within uniform lower and upper liquidity bounds, and the sum of monetary holdings across all assets must equal the nominal investment budget. In every scenario, the net benchmark-relative portfolio payoff—defined as the sum over all assets of the asset's gross return factor minus the scenario's target benchmark factor, multiplied by that asset's monetary holding—is decomposed into a nonnegative upside deviation ("call" side) minus a nonnegative downside deviation ("put" side).

The probability-weighted expected downside deviation across all scenarios cannot exceed a prescribed shortfall allowance. Determine the monetary asset holdings and scenario upside and downside deviations that maximize the probability-weighted expected upside deviation.

Available input files:
- data/assets.csv — investable equity market indices. Columns: asset.
- data/scenarios.csv — equally likely historical scenarios and target benchmark gross return factors. Columns: scenario, target_index.
- data/asset_returns.csv — periodic net return of each asset in each scenario. Columns: asset, scenario, asset_return.
- data/parameters.csv — scalar model parameters. Columns: parameter, value (budget, omega, min_holding, max_holding).
