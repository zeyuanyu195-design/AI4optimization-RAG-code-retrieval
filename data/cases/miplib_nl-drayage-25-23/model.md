Sets
- O = {0, ..., N - 1}: transport orders (data/problem_structure.csv: N)
- C = {0, ..., M - 1}: available chassis, where chassis o is the primary chassis for order o (data/problem_structure.csv: M)
- K: event timestamp indices (data/time_bounds.csv: time_id)
- G subseteq O: referenced order group (data/order_groups.csv: order_id)
- R^{pair}, R^{ch}: pair-time link rules and chassis-time aggregate rules (data/pair_time_link_rules.csv, data/chassis_time_rules.csv)

Parameters
- c_0: baseline assignment cost for unlisted pairs (data/problem_structure.csv: baseline_assignment_cost)
- c_{o,j}: assignment cost for pairing order o in O with chassis j in C, equal to c_0 if unlisted (data/assignment_costs.csv: cost)
- l_k, u_k: lower and upper bounds for timestamp k in K (data/time_bounds.csv: lower_bound, upper_bound)
- sigma^{pair}, M_{big}: comparison sense (G: >=, L: <=, E: =) and big-M constant for R^{pair} (data/problem_structure.csv: pair_time_link_default_sense, pair_time_link_big_m)
- b_r, o_r, a_r, k^{from}_r, k^{to}_r, alpha_r: RHS, order, alternative chassis, start/end timestamps, and primary-choice coefficient for r in R^{pair} (data/pair_time_link_rules.csv)
- sigma^{ch}, b^{ch}: comparison sense and RHS for R^{ch} (data/problem_structure.csv: chassis_time_default_sense, chassis_time_default_rhs)
- j_q, k_q, beta_q: chassis, timestamp, and assignment coefficient for q in R^{ch} (data/chassis_time_rules.csv)

Variables
- x_{o,j} in {0, 1}, binary: 1 if order o is paired with chassis j, for all o in O, j in C
- t_k in [l_k, u_k], continuous: event timestamp k, for all k in K

Objective
- min c_0 * N + sum_{o in O} sum_{j in C} (c_{o,j} - c_0) * x_{o,j}

Constraints
- Order coverage: sum_{j in C} x_{o,j} = 1, for all o in O
- Chassis utilization: sum_{o in O} x_{o,j} = 1, for all j in C
- Pair-time link rules: (t_{k^{to}_r} - t_{k^{from}_r}) + alpha_r * x_{o_r, o_r} - M_{big} * x_{o_r, a_r} (sigma^{pair}) b_r, for all r in R^{pair}
- Chassis-time aggregate rules: t_{k_q} + beta_q * sum_{o in G} x_{o, j_q} (sigma^{ch}) b^{ch}, for all q in R^{ch}
