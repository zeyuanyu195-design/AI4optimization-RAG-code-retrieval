Sets
- J: ordered project jobs (data/jobs.csv: job), with terminal sink job j_{end} = last element of J
- R: renewable resources (data/resources.csv: resource)
- S ⊆ J × J: finish-to-start precedence pairs (data/precedences.csv: predecessor, successor)
- T = {0, 1, …, H − 1}: discrete 0-based time periods, where H = Σ_{j∈J} p_j

Parameters
- p_j: integer processing duration of job j ∈ J (data/jobs.csv: duration)
- c_r: per-period available capacity of renewable resource r ∈ R (data/resources.csv: capacity)
- u_{j,r}: per-period consumption of resource r ∈ R by job j ∈ J while active (data/resource_usage.csv: usage)

Variables
- x_{j,t} ∈ {0, 1}, binary: 1 if job j ∈ J begins at discrete time t ∈ T, 0 otherwise, ∀ j ∈ J, t ∈ T

Objective
- min Σ_{t∈T} t · x_{j_{end}, t}

Constraints
- Single start time per job: Σ_{t∈T} x_{j,t} = 1, ∀ j ∈ J
- Renewable resource capacity: Σ_{j∈J} Σ_{t_2 = max(0, t − p_j + 1)}^{t} u_{j,r} · x_{j,t_2} ≤ c_r, ∀ r ∈ R, t ∈ T
- Finish-to-start precedence: Σ_{t∈T} t · x_{s,t} − Σ_{t∈T} t · x_{j,t} ≥ p_j, ∀ (j, s) ∈ S
