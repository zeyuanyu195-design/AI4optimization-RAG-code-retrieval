Sets
- I: items (items.csv: item)
- K = {1,…,|I|}: sequence positions
- M: machines ordered by stage, M = (m_1,…,m_|M|) (machines.csv: machine, stage)

Parameters
- p_mi: processing time of item i on machine m (processing_times.csv: duration)

Variables
- r_ik ∈ {0,1}: 1 if item i is in position k, ∀ i ∈ I, k ∈ K
- s_mk ≥ 0, continuous: start time of position k on machine m
- c_mk ≥ 0, continuous: completion time of position k on machine m
- C free, continuous: makespan

Objective
- min C

Constraints
- One item per position: Σ_{i∈I} r_ik = 1, ∀ k ∈ K
- One position per item: Σ_{k∈K} r_ik = 1, ∀ i ∈ I
- Completion: c_mk = s_mk + Σ_{i∈I} p_mi·r_ik, ∀ m ∈ M, k ∈ K
- Same machine, next position: s_{m,k+1} ≥ c_mk, ∀ m ∈ M, k = 1,…,|K|−1
- Same position, next machine: s_{m_{j+1},k} ≥ c_{m_j,k}, ∀ j = 1,…,|M|−1, k ∈ K
- Makespan: C ≥ c_{m_|M|, |K|}
