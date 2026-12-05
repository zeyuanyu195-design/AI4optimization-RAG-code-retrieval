Sets
- I = {0..m−1}: serial machines i (instance.json: n_machines)
- J = {0..n−1}: jobs j, k (instance.json: n_jobs)

Parameters (from data/instance.json)
- p_{ij}: processing time of job j ∈ J on machine i ∈ I (processing_times[i][j])
- d_j: hard due date of job j ∈ J (due_dates[j])
- M = Σ_{i∈I} Σ_{j∈J} p_{ij}: big-M upper bound on operation completion times

Variables
- x_{jk} ∈ {0,1}: 1 if job k immediately follows job j in the sequence, ∀ j, k ∈ J
- S_{ij} ≥ 0, continuous: start time of job j on machine i, ∀ i ∈ I, j ∈ J
- C_max ≥ 0, continuous: makespan across all jobs

Objective
- Minimize makespan:
  min C_max

Constraints
- Makespan definition: C_max − S_{m−1,j} ≥ p_{m−1,j}, ∀ j ∈ J
- Disjunctive machine sequencing: S_{ik} − S_{ij} − M · x_{jk} ≥ p_{ij} − M, ∀ i ∈ I, j, k ∈ J (j ≠ k)
- No-wait linkage: S_{i+1,j} − S_{ij} = p_{ij}, ∀ i ∈ {0..m−2}, j ∈ J
- Due-date compliance: S_{m−1,j} ≤ d_j − p_{m−1,j}, ∀ j ∈ J
- Predecessor degree: Σ_{j∈J} x_{jk} ≤ 1, ∀ k ∈ J
- Successor degree: Σ_{k∈J} x_{jk} ≤ 1, ∀ j ∈ J
- No antiparallel pairs: x_{jk} + x_{kj} ≤ 1, ∀ j, k ∈ J with j < k
- Hamiltonian path cardinality: Σ_{j∈J} Σ_{k∈J} x_{jk} = n − 1
- No self-loops: x_{jj} = 0, ∀ j ∈ J
