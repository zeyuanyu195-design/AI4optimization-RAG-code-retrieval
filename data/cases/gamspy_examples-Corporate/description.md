An institutional investor constructs an integrated corporate bond index-tracking portfolio across individual securities partitioned into disjoint broad asset classes over a set of equiprobable return scenarios. Each security belongs to one broad asset class and carries a raw index weight; normalizing these raw weights by their sum across all securities yields each security's normalized index weight, and summing normalized security weights within each broad asset class yields that class's broad weight.

Under every scenario, each broad asset class's weighted return contribution equals the sum over securities in that class of the security's normalized index weight times its scenario return, and the overall benchmark index return in that scenario equals the sum over broad asset classes of the class's broad weight times its weighted return contribution. Each scenario has equal probability equal to the reciprocal of the number of scenarios.

Choose nonnegative portfolio investment fractions across all securities summing to the target total allocation weight, together with unrestricted scenario portfolio return variables defined as the portfolio-weighted sum of security scenario returns, so that in every scenario the portfolio return is at least the benchmark index return minus a downside tolerance, while maximizing expected portfolio return across all scenarios.

Available input files:
- data/broad_classes.csv — broad asset classes: broad_class.
- data/assets.csv — securities, their broad asset class membership, and raw index weights: asset, broad_class, raw_weight.
- data/scenarios.csv — return scenarios: scenario.
- data/asset_returns.csv — security scenario returns (unlisted pairs have zero return): asset, scenario, asset_return.
- data/parameters.csv — scalar parameters (parameter, value): current_weight, eps_tolerance.
