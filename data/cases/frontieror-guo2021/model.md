Sets
- `P = {0, ..., num_patients - 1}`: patients (`instance.json: patients`), partitioned into mandatory `P_mand` (`is_mandatory = true`) and non-mandatory `P_opt = P \ P_mand`
- `H = {0, ..., num_hospitals - 1}`: hospitals (`instance.json: hospitals`)
- `D = {0, ..., num_days - 1}`: planning days (`hospitals[].days[].day_id`)
- `R = {0, ..., num_ors_per_hospital - 1}`: operating rooms per hospital (`num_ors_per_hospital`)
- `S = {0, ..., num_scenarios - 1}`: equally likely surgery-duration scenarios (`instance.json: scenarios`)

Parameters
- `G_{h,d}`: surgical suite opening cost at hospital `h` on day `d` (`hospitals[h].days[d].G_hd`)
- `F_{h,d}`: operating room opening cost at hospital `h` on day `d` (`hospitals[h].days[d].F_hd`)
- `B_{h,d}`: operating time limit in minutes per OR at hospital `h` on day `d` (`hospitals[h].days[d].B_hd`)
- `c^{sched}_{d,p}`: scheduling cost adjustment (<= 0 benefit) for patient `p` on day `d` (`patients[p].c_sched_per_day[str(d+1)]`)
- `c^{unsched}_p`: postponement penalty for patient `p` (`patients[p].c_unsched`)
- `c^{cancel}_p`: surgery cancellation penalty for patient `p` (`patients[p].c_cancel`)
- `T_{s,p}`: realized surgery duration in minutes of patient `p` in scenario `s` (`scenarios[s].surgery_durations_minutes[p]`)

Variables
- `u_{h,d} in {0, 1}`: 1 if surgical suite of hospital `h` opens on day `d`, `for all h in H, d in D`
- `y_{h,d,r} in {0, 1}`: 1 if OR `r` of hospital `h` opens on day `d`, `for all h in H, d in D, r in R`
- `x_{h,d,p,r} in {0, 1}`: 1 if patient `p` is scheduled in OR `r` of hospital `h` on day `d`, `for all h in H, d in D, p in P, r in R`
- `w_p in {0, 1}`: 1 if non-mandatory patient `p` is postponed, `for all p in P_opt`
- `z_{s,h,d,p,r} in {0, 1}`: 1 if patient `p` is operated in OR `r` of hospital `h` on day `d` in scenario `s`, `for all s in S, h in H, d in D, p in P, r in R`

Objective
- `min sum_{h in H, d in D} G_{h,d} u_{h,d} + sum_{h in H, d in D, r in R} F_{h,d} y_{h,d,r} + sum_{h in H, d in D, p in P, r in R} c^{sched}_{d,p} x_{h,d,p,r} + sum_{p in P_opt} c^{unsched}_p w_p + (1/|S|) sum_{s in S, h in H, d in D, p in P, r in R} c^{cancel}_p (x_{h,d,p,r} - z_{s,h,d,p,r})`

Constraints
- Mandatory scheduling: `sum_{h in H, d in D, r in R} x_{h,d,p,r} = 1, for all p in P_mand`
- Non-mandatory scheduling or postponement: `sum_{h in H, d in D, r in R} x_{h,d,p,r} + w_p = 1, for all p in P_opt`
- OR opening symmetry-breaking: `y_{h,d,r} <= y_{h,d,r-1}, for all h in H, d in D, r in R \ {0}`
- OR assignment symmetry-breaking: `sum_{p in P} c^{cancel}_p x_{h,d,p,r} <= sum_{p in P} c^{cancel}_p x_{h,d,p,r-1}, for all h in H, d in D, r in R \ {0}`
- Suite-OR linking: `y_{h,d,r} <= u_{h,d}, for all h in H, d in D, r in R`
- OR-patient assignment linking: `x_{h,d,p,r} <= y_{h,d,r}, for all h in H, d in D, p in P, r in R`
- Scenario OR time capacity: `sum_{p in P} T_{s,p} z_{s,h,d,p,r} <= B_{h,d} y_{h,d,r}, for all s in S, h in H, d in D, r in R`
- Scenario operation linking: `z_{s,h,d,p,r} <= x_{h,d,p,r}, for all s in S, h in H, d in D, p in P, r in R`
