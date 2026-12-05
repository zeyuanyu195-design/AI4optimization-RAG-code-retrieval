A media scheduler plans actions across periods and channels subject to quota, cross-channel promotion, and rolling-window cadence rules, minimizing total penalty on discouraged headline placements.

In each period `t`, exactly one channel receives the headline placement, and over the full horizon each channel `j` must receive the headline placement `headline_quota` times. Each period `t` must also designate `support_quota` channels as support hosts. For every `(t, j)` pair, channel `j` takes exactly one mutually exclusive action: headline placement, support hosting, or sending a directed promotion to one allowed target channel `u` listed in `promo_requirements.csv`.

Whenever channel `j` promotes into channel `u` in period `t`, channel `u` must act as a support host in period `t`, and each channel `u` may receive at most one incoming promotion in any single period. Over the horizon, each allowed directed pair `(j, u)` must be used `required_count` times.

In addition, every row in `cadence_rules.csv` enforces an upper (`LE`) or lower (`GE`) bound `rhs` on channel `j` summed over the arithmetic period window `start_period + step * s` for `s = 0, ..., length - 1`, where `target` counts support hosting (`B`), headline or support hosting (`AB`), or outgoing promotions (`Csum`). Minimize the sum of `penalty_weight` over discouraged `(period_id, channel_id)` headline placements selected.

Available input files:
- data/periods.csv: period_id.
- data/channels.csv: channel_id.
- data/headline_quota.csv: channel_id, headline_quota.
- data/support_quota.csv: period_id, support_quota.
- data/promo_requirements.csv: sender_channel_id, target_channel_id, required_count.
- data/penalized_headline.csv: period_id, channel_id, penalty_weight.
- data/cadence_rules.csv: rule_id, target, sense, channel_id, start_period, step, length, rhs.
