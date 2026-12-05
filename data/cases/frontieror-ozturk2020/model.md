Sets
- J = {0..N−1}: jobs j (instance.json: num_jobs, jobs)
- K = {0..N−1}: batch positions k per machine (up to N batches)
- M_set = {0..M−1}: identical parallel batch machines m (instance.json: num_machines)

Parameters (from data/instance.json)
- Cap: batch capacity of each machine (batch_capacity)
- r_j: release date of job j (jobs[j].release_date)
- p_j: processing time of job j (jobs[j].processing_time)
- v_j: size of job j (jobs[j].size)
- Q = Σ_{j∈J} r_j + Σ_{j∈J} p_j + max_{j∈J} r_j + max_{j∈J} p_j: big-M completion-time upper bound

Variables
- x_{j,k,m} ∈ {0,1}: 1 if job j is assigned to batch k on machine m, ∀ j ∈ J, k ∈ K, m ∈ M_set
- P_{k,m} ≥ 0, continuous: processing duration of batch k on machine m, ∀ k ∈ K, m ∈ M_set
- S_{k,m} ≥ 0, continuous: start time of batch k on machine m, ∀ k ∈ K, m ∈ M_set
- C_j ≥ 0, continuous: completion time of job j, ∀ j ∈ J

Objective
- Minimize total completion (flow) time:
  min Σ_{j∈J} C_j

Constraints
- Job assignment: Σ_{k∈K} Σ_{m∈M_set} x_{j,k,m} = 1, ∀ j ∈ J
- Batch capacity: Σ_{j∈J} v_j · x_{j,k,m} ≤ Cap, ∀ k ∈ K, m ∈ M_set
- Batch processing duration: P_{k,m} − p_j · x_{j,k,m} ≥ 0, ∀ j ∈ J, k ∈ K, m ∈ M_set
- Batch release readiness: S_{k,m} − r_j · x_{j,k,m} ≥ 0, ∀ j ∈ J, k ∈ K, m ∈ M_set
- Machine batch sequencing: S_{k,m} − S_{k−1,m} − P_{k−1,m} ≥ 0, ∀ k ∈ {1..N−1}, m ∈ M_set
- Job completion linking: C_j − S_{k,m} − P_{k,m} − Q · x_{j,k,m} ≥ −Q, ∀ j ∈ J, k ∈ K, m ∈ M_set
