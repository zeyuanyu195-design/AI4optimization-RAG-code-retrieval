A university campus building schedules on-site solar power usage, battery charging and discharging, and grid electricity purchases across chronologically ordered 30-minute intervals over a six-day operating week. In each period `t`, total electricity demand equals scheduled class demand (`sched_demand`) plus baseline building demand (`build_demand`). Available solar generation in period `t` is obtained by rounding the forecast column `yhat` to `solar_round_decimals` decimal places. Grid electricity can be purchased at the period's expected tariff `price` (selling power back to the grid is not allowed).

The building operates a set of storage batteries, each characterized by a storage capacity (`capacity`), an initial stored-energy level (`initial`), and a charging transfer retention factor (`p_loss`). In every period `t`, each battery `b` has non-negative charging input `flow_in[b,t]`, non-negative discharging output `flow_out[b,t]`, end-of-period stored energy `state[b,t]` bounded between zero and `capacity`, and a binary mode indicator `zwitch[b,t]` preventing simultaneous charging and discharging: `flow_in[b,t] <= max_flow * zwitch[b,t]` and `flow_out[b,t] <= max_flow * (1 - zwitch[b,t])`.

Solar generation in period `t` limits the sum of battery charging inputs and direct solar supply `gen[t]`, so `sum_b flow_in[b,t] + gen[t] <= solar[t]`. Stored energy evolves according to `state[b,0] = initial[b] + p_loss[b] * flow_in[b,0] - flow_out[b,0]` in the first period and `state[b,t] = state[b,t-1] + p_loss[b] * flow_in[b,t] - flow_out[b,t]` in every subsequent period. Period demand must be satisfied via the building power balance `sum_b (flow_out[b,t] - p_loss[b] * flow_in[b,t]) + gen[t] + grid[t] = sched_demand[t] + build_demand[t]`.

Choose battery flows, battery states, charging indicators, direct solar usage, and grid purchases to minimize the total expected cost of grid electricity over the horizon.

Available input files (paths relative to working directory):
- data/batteries.csv — battery specifications. Columns: battery, capacity, p_loss, initial.
- data/pred_solar_values.csv — chronological solar forecast rows. Columns: trend, yhat_lower, yhat_upper, trend_lower, trend_upper, additive_terms, additive_terms_lower, additive_terms_upper, daily, daily_lower, daily_upper, multiplicative_terms, multiplicative_terms_lower, multiplicative_terms_upper, weekly, weekly_lower, weekly_upper, yhat.
- data/schedule_demand.csv — chronological course electricity demand. Columns: start_timestamp, sched_demand.
- data/building_demand.csv — chronological base building electricity demand. Columns: weekday, time, build_demand.
- data/expected_price.csv — chronological electricity tariffs (uses `price`). Columns: weekday, time, price, price2.
- data/parameters.csv — scalar parameters (parameter, value): max_flow, solar_round_decimals.
