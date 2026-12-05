Sets
- J: set of jobs to sequence on the single machine (data/jobs.csv: job)

Parameters
- p_j: processing duration of job j ∈ J (data/jobs.csv: processing_time)
- r_j: earliest start (release) time of job j ∈ J (data/jobs.csv: release_time)
- w_j: objective weight of job j ∈ J (data/jobs.csv: weight)
- M = max_{j∈J} r_j + Σ_{j∈J} p_j: big-M horizon constant for disjunctive sequencing

Variables
- s_j ≥ r_j, continuous: start time of job j, ∀ j ∈ J
- x_{j,k} ∈ {0, 1}, binary: 1 if job j precedes job k on the machine, 0 otherwise, ∀ j ∈ J, k ∈ J, j ≠ k

Objective
- min Σ_{j∈J} w_j · s_j

Constraints
- Disjunctive non-overlap bound: s_j − s_k + M · x_{j,k} ≤ M − p_j, ∀ j ∈ J, k ∈ J, j ≠ k
- Pairwise tournament ordering: x_{j,k} + x_{k,j} = 1, ∀ j ∈ J, k ∈ J, j < k
