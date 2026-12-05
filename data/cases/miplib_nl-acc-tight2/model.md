Sets
- T: chronological periods (data/periods.csv: period_id)
- J: channels (data/channels.csv: channel_id)
- E subseteq J x J: allowed directed promotion pairs (j, u), with E^+_j = {u : (j, u) in E} and E^-_u = {j : (j, u) in E} (data/promo_requirements.csv: sender_channel_id, target_channel_id)
- R: cadence window rules r, with window W_r = {start_r + step_r * s : s = 0, ..., length_r - 1} (data/cadence_rules.csv)

Parameters
- q^H_j: required horizon headline count for channel j (data/headline_quota.csv: headline_quota)
- q^S_t: required support-host count in period t (data/support_quota.csv: support_quota)
- c^{req}_{j,u}: required horizon count for directed promotion (j, u) in E (data/promo_requirements.csv: required_count)
- w_{t,j} >= 0: penalty weight if channel j takes headline in period t, 0 if unlisted (data/penalized_headline.csv: penalty_weight)
- target_r in {B, AB, Csum}, sense_r in {LE, GE}, j_r in J, rhs_r: target expression, inequality sense, channel, and bound for rule r in R (data/cadence_rules.csv)

Variables
- A_{t,j} in {0, 1}, binary: 1 if channel j receives headline placement in period t, for all t in T, j in J
- B_{t,j} in {0, 1}, binary: 1 if channel j acts as support host in period t, for all t in T, j in J
- P_{t,j,u} in {0, 1}, binary: 1 if channel j sends a promotion to channel u in period t, for all t in T, (j, u) in E

Objective
- min sum_{t in T} sum_{j in J} w_{t,j} * A_{t,j}

Constraints
- Period headline count: sum_{j in J} A_{t,j} = 1, for all t in T
- Channel headline quota: sum_{t in T} A_{t,j} = q^H_j, for all j in J
- Period support quota: sum_{j in J} B_{t,j} = q^S_t, for all t in T
- Action partition: A_{t,j} + B_{t,j} + sum_{u in E^+_j} P_{t,j,u} = 1, for all t in T, j in J
- Host requirement for target: B_{t,u} - P_{t,j,u} >= 0, for all t in T, (j, u) in E
- Horizon promotion count: sum_{t in T} P_{t,j,u} = c^{req}_{j,u}, for all (j, u) in E
- Incoming promotion limit: sum_{j in E^-_u} P_{t,j,u} <= 1, for all t in T, u in J
- Cadence windows: for all r in R, expr_r (<= if sense_r = LE else >=) rhs_r, where expr_r = sum_{t in W_r} B_{t,j_r} (target_r = B), sum_{t in W_r} (A_{t,j_r} + B_{t,j_r}) (target_r = AB), or sum_{t in W_r} sum_{u in E^+_{j_r}} P_{t,j_r,u} (target_r = Csum)
