Sets
- J: ordered set of jobs with final job j* = last(J) (data/jobs.csv: job)
- P subseteq J x J: finish-to-start precedence pairs (data/precedences.csv: predecessor, successor)
- R: renewable resources (data/resource_limits.csv: resource)
- T_j = {1, ..., T - p_j + 1}: feasible start periods for job j in J
- T_cap = {1, ..., T - p_{j*} + 1}: periods in which resource capacity limits are enforced

Parameters
- T: planning horizon length in periods (data/parameters.csv: horizon_periods)
- p_j: processing duration of job j (data/jobs.csv: processing_time)
- a_{j,r,tau}: usage of resource r by job j at elapsed offset tau in {0, ..., p_j - 1} after starting (data/resource_usage.csv: usage)
- RUB_{r,t}: upper bound on resource r in period t (data/resource_limits.csv: upper_bound)
- c_{j,t} = t - 1 + p_j: completion-time cost when job j starts in period t in T_j

Variables
- x_{j,t} in {0, 1}: 1 if job j starts in period t, 0 otherwise, for all j in J, t in T_j
- s_j >= 0, continuous: zero-based start time of job j, for all j in J

Objective
- min sum_{j in J} sum_{t in T_j} c_{j,t} * x_{j,t}

Constraints
- Single start per job: sum_{t in T_j} x_{j,t} = 1, for all j in J
- Start-time definition: sum_{t in T_j : t >= 2} (t - 1) * x_{j,t} - s_j = 0, for all j in J
- Resource capacity: sum_{j in J} sum_{t' = max(t - p_j + 1, 1)}^{min(t, T - p_j + 1)} a_{j,r,t-t'} * x_{j,t'} <= RUB_{r,t}, for all t in T_cap, r in R
- Precedence relations: s_k - s_j >= p_j, for all (j, k) in P
