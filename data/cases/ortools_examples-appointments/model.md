Sets
- T: appointment types (data/appointment_types.csv: type)
- J: feasible single-worker daily schedule patterns, enumerated as all integer tuples (a_{j,t})_{t∈T} ∈ Z_+^{|T|} satisfying L_min ≤ Σ_{t∈T} (τ_t + c_comm) · a_{j,t} ≤ L_max

Parameters
- τ_t: service duration in minutes of appointment type t ∈ T (data/appointment_types.csv: duration_minutes)
- r_t = p_t / 100: ideal fraction of total appointments for type t ∈ T, from percentage p_t (data/appointment_types.csv: ideal_ratio_pct)
- L_min, L_max: minimum and maximum acceptable daily worker load in minutes (data/parameters.csv: load_min, load_max)
- c_comm: commute time in minutes added to every appointment (data/parameters.csv: commute_time)
- W: total number of workers to schedule (data/parameters.csv: num_workers)
- a_{j,t}: count of type-t appointments in feasible daily pattern j ∈ J
- U = W · max_{j∈J} Σ_{t∈T} a_{j,t}: upper bound on total scheduled appointments

Variables
- s_j ∈ {0, 1, …, W}, integer: number of workers assigned daily schedule pattern j, ∀ j ∈ J
- y_t ∈ {0, 1, …, U}, integer: total scheduled appointments of type t across all workers, ∀ t ∈ T
- z ∈ {0, 1, …, U}, integer: grand total scheduled appointments across all types
- d_t ∈ [0, U], continuous: absolute deviation |y_t - r_t · z| for appointment type t, ∀ t ∈ T

Objective
- max z - Σ_{t∈T} d_t

Constraints
- Type count aggregation: Σ_{j∈J} a_{j,t} · s_j - y_t = 0, ∀ t ∈ T
- Total appointment count: Σ_{t∈T} y_t - z = 0
- Full crew assignment: Σ_{j∈J} s_j = W
- Positive ratio deviation bound: d_t - y_t + r_t · z ≥ 0, ∀ t ∈ T
- Negative ratio deviation bound: d_t + y_t - r_t · z ≥ 0, ∀ t ∈ T
