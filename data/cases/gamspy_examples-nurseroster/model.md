Sets
- N: nurses (data/nurses.csv: nurse), partitioned into N_S (role = `senior`) and N_J (role = `junior`)
- W: weeks (data/weeks.csv: week)
- D: days of the week (data/days.csv: day), including `fri`, `sat`, `sun`
- S: daily shifts (data/shifts.csv: shift), including `night`

Parameters
- dem_{d,s}: required nurses on day d in shift s (data/demand.csv: required_nurses)
- d_min, d_max: minimum and maximum working days per nurse (data/parameters.csv: min_days, max_days)
- w_max: maximum working weekends per nurse (data/parameters.csv: max_weekends)
- c_inc, c_night, c_unsup: penalty weights for incomplete weekend, Friday night before free weekend, and unsupervised junior shift (data/parameters.csv: cost_incomplete, cost_night, cost_unsupervised)

Variables
- x_{n,w,d,s} ∈ {0,1}: 1 if nurse n works shift s on day d of week w, ∀ n ∈ N, w ∈ W, d ∈ D, s ∈ S
- y_{n,w,d} ∈ {0,1}: 1 if nurse n works any shift on day d of week w, ∀ n ∈ N, w ∈ W, d ∈ D
- u_{n,w} ∈ {0,1}: 1 if nurse n works on `sat` or `sun` in week w, ∀ n ∈ N, w ∈ W
- q_{n,w} ∈ {0,1}: 1 if nurse n works an incomplete weekend (`sat` XOR `sun`) in week w, ∀ n ∈ N, w ∈ W
- f_{n,w} ∈ {0,1}: 1 if nurse n works Friday `night` before a free weekend in week w, ∀ n ∈ N, w ∈ W
- z_{w,d,s} ∈ {0,1}: 1 if at least one senior nurse works shift (w,d,s), ∀ w ∈ W, d ∈ D, s ∈ S
- v_{j,w,d,s} ∈ {0,1}: 1 if junior nurse j works shift (w,d,s) with no senior on duty, ∀ j ∈ N_J, w ∈ W, d ∈ D, s ∈ S

Objective
- min c_inc Σ_{n∈N} Σ_{w∈W} q_{n,w} + c_night Σ_{n∈N} Σ_{w∈W} f_{n,w} + c_unsup Σ_{j∈N_J} Σ_{w∈W} Σ_{d∈D} Σ_{s∈S} v_{j,w,d,s}

Constraints
- Shift coverage: Σ_{n∈N} x_{n,w,d,s} ≥ dem_{d,s}, ∀ w ∈ W, d ∈ D, s ∈ S
- Daily shift link: y_{n,w,d} = Σ_{s∈S} x_{n,w,d,s}, ∀ n ∈ N, w ∈ W, d ∈ D
- Working day limits: d_min ≤ Σ_{w∈W} Σ_{d∈D} y_{n,w,d} ≤ d_max, ∀ n ∈ N
- Working weekend equivalence and cap: u_{n,w} ≥ y_{n,w,sat}, u_{n,w} ≥ y_{n,w,sun}, u_{n,w} ≤ y_{n,w,sat} + y_{n,w,sun} (∀ n ∈ N, w ∈ W); Σ_{w∈W} u_{n,w} ≤ w_max (∀ n ∈ N)
- Incomplete weekend (XOR): q_{n,w} ≥ y_{n,w,sat} − y_{n,w,sun}, q_{n,w} ≥ y_{n,w,sun} − y_{n,w,sat}, q_{n,w} ≤ y_{n,w,sat} + y_{n,w,sun}, q_{n,w} ≤ 2 − y_{n,w,sat} − y_{n,w,sun}, ∀ n ∈ N, w ∈ W
- Night before free weekend: f_{n,w} ≥ x_{n,w,fri,night} − u_{n,w}, f_{n,w} ≤ x_{n,w,fri,night}, f_{n,w} ≤ 1 − u_{n,w}, ∀ n ∈ N, w ∈ W
- Senior presence (OR): z_{w,d,s} ≥ x_{n,w,d,s} (∀ n ∈ N_S), z_{w,d,s} ≤ Σ_{n∈N_S} x_{n,w,d,s}, ∀ w ∈ W, d ∈ D, s ∈ S
- Unsupervised junior shift: v_{j,w,d,s} ≥ x_{j,w,d,s} − z_{w,d,s}, v_{j,w,d,s} ≤ x_{j,w,d,s}, v_{j,w,d,s} ≤ 1 − z_{w,d,s}, ∀ j ∈ N_J, w ∈ W, d ∈ D, s ∈ S
