Sets
- B: storage batteries (data/batteries.csv: battery)
- T = {0, …, |T| − 1}: ordered 30-minute time periods aligned across the time-series files (data/pred_solar_values.csv rows)

Parameters
- c_b: maximum energy storage capacity of battery b ∈ B (data/batteries.csv: capacity)
- p_b: charging retention proportion of battery b ∈ B (data/batteries.csv: p_loss)
- q_b: initial stored energy of battery b ∈ B (data/batteries.csv: initial)
- F_{max}: per-period charge/discharge rate cap (data/parameters.csv: max_flow)
- r_d: rounding precision for solar forecast (data/parameters.csv: solar_round_decimals)
- solar_t = round(yhat_t, r_d): available solar energy in period t ∈ T (data/pred_solar_values.csv: yhat)
- d_t = sched\_demand_t + build\_demand_t: total building and class demand in period t ∈ T (data/schedule_demand.csv: sched_demand; data/building_demand.csv: build_demand)
- π_t: expected grid electricity price in period t ∈ T (data/expected_price.csv: price)

Variables
- f_{b,t}^{in} ≥ 0, continuous: energy flow into battery b in period t, ∀ b ∈ B, t ∈ T
- f_{b,t}^{out} ≥ 0, continuous: energy discharged from battery b in period t, ∀ b ∈ B, t ∈ T
- 0 ≤ s_{b,t} ≤ c_b, continuous: stored energy state of battery b at end of period t, ∀ b ∈ B, t ∈ T
- z_{b,t} ∈ {0, 1}, binary: charge/discharge switch for battery b in period t, ∀ b ∈ B, t ∈ T
- gen_t ≥ 0, continuous: solar energy used directly in period t, ∀ t ∈ T
- grid_t ≥ 0, continuous: electricity purchased from the grid in period t, ∀ t ∈ T

Objective
- min Σ_{t∈T} π_t · grid_t

Constraints
- Building power balance: Σ_{b∈B} (f_{b,t}^{out} − p_b · f_{b,t}^{in}) + gen_t + grid_t = d_t, ∀ t ∈ T
- Initial battery state: s_{b,0} − p_b · f_{b,0}^{in} + f_{b,0}^{out} = q_b, ∀ b ∈ B
- Subsequent battery states: s_{b,t} − s_{b,t−1} − p_b · f_{b,t}^{in} + f_{b,t}^{out} = 0, ∀ b ∈ B, t ∈ T ∖ {0}
- Solar availability cap: Σ_{b∈B} f_{b,t}^{in} + gen_t ≤ solar_t, ∀ t ∈ T
- Non-simultaneous charge/discharge limits: f_{b,t}^{in} − F_{max} · z_{b,t} ≤ 0 and f_{b,t}^{out} + F_{max} · z_{b,t} ≤ F_{max}, ∀ b ∈ B, t ∈ T
