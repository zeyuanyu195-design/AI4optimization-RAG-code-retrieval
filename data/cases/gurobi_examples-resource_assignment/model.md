Sets
- R: technician routes (data/routes.csv: Route ID)
- O: customer orders (data/orders.csv: Customer Name)
- V = {0, …, K − 1}: available service vans, where K = resource_limit (data/parameters.csv)
- P = {(r, h) ∈ R × R : r ≠ h}: ordered pairs of distinct routes; P_< = {(r, h) ∈ P : r < h}

Parameters
- r(o) ∈ R: route covering customer order o (data/orders.csv: Route ID)
- b_r^E, b_r^L: earliest and latest start times of route r (data/routes.csv: Earliest Start Time, Latest Start Time)
- f_r^E, f_r^L: earliest and latest end times of route r (data/routes.csv: Earliest End Time, Latest End Time)
- t_r: total duration of route r (data/routes.csv: Total Time)
- T_0, T_max: horizon start and end minutes (data/parameters.csv: earliest_time, latest_time), with big-M M = T_max
- W: primary priority weight on covered orders (data/parameters.csv: order_coverage_weight)

Variables
- u_o ∈ {0, 1}, binary: 1 if customer order o is covered, ∀ o ∈ O
- x_r ∈ {0, 1}, binary: 1 if route r is operated, ∀ r ∈ R
- y_{r,v} ∈ {0, 1}, binary: 1 if route r is assigned to van v, ∀ r ∈ R, v ∈ V
- z_v ∈ {0, 1}, binary: 1 if van v is used, ∀ v ∈ V
- T_0 ≤ s_r ≤ T_max, T_0 ≤ e_r ≤ T_max, continuous: scheduled start and end times of route r, ∀ r ∈ R
- δ_{r,h} ∈ {0, 1}, binary: 1 if routes r and h share a van and r precedes h, ∀ (r, h) ∈ P

Objective
- min −W · Σ_{o∈O} u_o + Σ_{v∈V} z_v

Constraints
- Order coverage: x_{r(o)} − u_o = 0, ∀ o ∈ O
- Route-to-van assignment: Σ_{v∈V} y_{r,v} − x_r = 0, ∀ r ∈ R
- Van usage bounds: y_{r,v} − z_v ≤ 0, ∀ r ∈ R, v ∈ V; and Σ_{r∈R} y_{r,v} − z_v ≥ 0, ∀ v ∈ V
- Start/end windows and duration: b_r^E ≤ s_r ≤ b_r^L, f_r^E ≤ e_r ≤ f_r^L, and s_r − e_r = −t_r, ∀ r ∈ R
- Non-overlapping van schedules: s_h − e_r − M · δ_{r,h} ≥ −M and s_r − e_h − M · δ_{h,r} ≥ −M, ∀ (r, h) ∈ P_<
- Same-van ordering activation: y_{r,v} + y_{h,v} − δ_{r,h} − δ_{h,r} ≤ 1, ∀ (r, h) ∈ P_<, v ∈ V
