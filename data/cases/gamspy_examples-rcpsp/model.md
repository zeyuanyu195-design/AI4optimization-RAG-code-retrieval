Sets
- J: topologically ordered jobs (j_1, …, j_{|J|}) (data/jobs.csv: job), with dummy start j_1, dummy end lastJob = {j_{|J|}}, and actual jobs A = J ∖ {j_1, j_{|J|}}
- T: ordered time periods (data/periods.csv: period), with 1-based ordinal ord(t) ∈ {1, …, |T|}
- R: renewable resources (data/resources.csv: resource)
- Pred ⊆ J × J: direct finish-to-start precedence pairs (data/precedences.csv: predecessor, successor)
- TW = {(j, t) ∈ J × T : eft_j ≤ ord(t) ≤ lft_j}: feasible finishing-period window per job
- FW = {(j, t, τ) ∈ J × T × T : (j, τ) ∈ TW and ord(t) ≤ ord(τ) ≤ ord(t) + d_j − 1}: active-to-finish period triples

Parameters
- d_j: processing duration of job j (data/jobs.csv: duration)
- cap_r: available per-period capacity of renewable resource r (data/resources.csv: capacity)
- dem_{j,r}: units of resource r occupied per active period by job j (data/demands.csv: demand)
- eft_j: forward earliest finishing ordinal, eft_{j_1} = 1 and eft_j = max_{(i,j)∈Pred} (eft_i + d_j) for j ∈ J ∖ {j_1}
- lft_i: backward latest finishing ordinal, lft_i = min({|T|} ∪ {lft_j − d_j : (i,j) ∈ Pred}) for i ∈ J

Variables
- x_{j,t} ∈ {0, 1}, binary: 1 if job j finishes in period t, ∀ (j, t) ∈ TW

Objective
- min Σ_{t : (j_{|J|}, t) ∈ TW} (ord(t) − 1) · x_{j_{|J|}, t}

Constraints
- Single completion (once): Σ_{t : (j, t) ∈ TW} x_{j,t} = 1, ∀ j ∈ J
- Precedence relations (precedence): Σ_{t : (i, t) ∈ TW} ord(t) · x_{i,t} − Σ_{t : (j, t) ∈ TW} ord(t) · x_{j,t} ≤ −d_j, ∀ (i, j) ∈ Pred
- Renewable resource capacity (resusage): Σ_{j∈A} dem_{j,r} · (Σ_{τ : (j, t, τ) ∈ FW} x_{j,τ}) ≤ cap_r, ∀ r ∈ R, t ∈ T
