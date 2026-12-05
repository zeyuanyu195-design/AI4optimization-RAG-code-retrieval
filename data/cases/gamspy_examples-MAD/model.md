Sets
- I: candidate financial index assets (data/assets.csv: asset)
- L: historical return scenarios (data/scenarios.csv: scenario)

Parameters
- B: nominal investment budget (data/parameters.csv: budget)
- M: number of efficient-frontier divisions (data/parameters.csv: frontier_divisions)
- k: selected frontier step index (data/parameters.csv: frontier_step)
- r_{i,l}: net return rate of asset i in scenario l (data/asset_returns.csv: return_rate)
- \pi_l = 1 / |L|: equal probability of scenario l, \forall l \in L
- P_{i,l} = 1 + r_{i,l}: gross return (terminal value per unit invested) of asset i in scenario l
- \bar{P}_i = \sum_{l \in L} \pi_l P_{i,l}: expected gross return of asset i, \forall i \in I
- \mu_{\min} = \min_{i \in I} \bar{P}_i, \; \mu_{\max} = \max_{i \in I} \bar{P}_i
- \mu_{\text{target}} = \mu_{\min} + \frac{k}{M} (\mu_{\max} - \mu_{\min}): target expected gross return per unit of budget

Variables
- x_i \ge 0, continuous: monetary amount invested in asset i, \forall i \in I
- y_l \ge 0, continuous: absolute deviation of portfolio terminal value from its mean in scenario l, \forall l \in L

Objective
- \min \sum_{l \in L} \pi_l y_l

Constraints
- Budget allocation: \sum_{i \in I} x_i = B
- Target expected return: \sum_{i \in I} \bar{P}_i x_i \ge \mu_{\text{target}} B
- Positive scenario deviation: y_l - \sum_{i \in I} (P_{i,l} - \bar{P}_i) x_i \ge 0, \forall l \in L
- Negative scenario deviation: y_l - \sum_{i \in I} (\bar{P}_i - P_{i,l}) x_i \ge 0, \forall l \in L
