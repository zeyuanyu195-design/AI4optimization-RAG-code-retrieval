Sets
- I: ordered jobs (data/jobs.csv: job)
- S: ordered processing stages (data/stages.csv: stage)
- L = {(i,k,j) ∈ I × I × S : i < k, τ_ij > 0, τ_kj > 0}: ordered job pairs (i,k) that both require stage j

Parameters
- τ_ij ≥ 0: processing duration of job i on stage j (data/durations.csv: duration; 0 if unlisted)
- p_ij = Σ_{m∈S : m < j} τ_im: cumulative processing duration of job i prior to stage j, ∀ i ∈ I, j ∈ S
- D_i = Σ_{m∈S} τ_im: total processing duration of job i, ∀ i ∈ I
- T = Σ_{i∈I} D_i: horizon upper bound on job start times
- M^1_ikj = T + p_ij + τ_ij − p_kj and M^2_ikj = T + p_kj + τ_kj − p_ij: tight big-M constants for (i,k,j) ∈ L

Variables
- ms ≥ 0, continuous: overall schedule makespan
- 0 ≤ t_i ≤ T, continuous: start time of job i, ∀ i ∈ I
- y_ikj ∈ {0,1}, binary: 1 if job i precedes job k on stage j (0 if job k precedes job i), ∀ (i,k,j) ∈ L

Objective
- min ms

Constraints
- Job completion makespan: ms − t_i ≥ D_i, ∀ i ∈ I
- No clash (i before k on stage j when y_ikj = 1): t_i − t_k + M^1_ikj · y_ikj ≤ T, ∀ (i,k,j) ∈ L
- No clash (k before i on stage j when y_ikj = 0): t_k − t_i − M^2_ikj · y_ikj ≤ p_ij − p_kj − τ_kj, ∀ (i,k,j) ∈ L
