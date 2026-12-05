Sets
- J: jobs to schedule (data/processing_times.csv: job)
- I: machines in the shop (data/processing_times.csv: machine)
- S = {0, 1, …, |I| − 1}: ordered routing stage indices per job (data/machine_routes.csv: stage)

Parameters
- p_{j,i}: processing duration of job j ∈ J on machine i ∈ I (data/processing_times.csv: duration)
- μ_{j,s} ∈ I: machine visited by job j ∈ J at routing stage s ∈ S (data/machine_routes.csv: machine)
- M = Σ_{j∈J} Σ_{i∈I} p_{j,i}: horizon upper-bound constant for disjunctive non-overlap constraints

Variables
- C ≥ 0, continuous: overall schedule makespan
- x_{j,i} ≥ 0, continuous: start time of job j ∈ J on machine i ∈ I, ∀ j ∈ J, i ∈ I
- y_{j,k,i} ∈ {0, 1}, binary: disjunctive sequencing indicator for ordered distinct jobs j, k ∈ J (j ≠ k) on machine i ∈ I

Objective
- min C

Constraints
- Technological routing precedence: x_{j, μ_{j,s}} − x_{j, μ_{j,s−1}} ≥ p_{j, μ_{j,s−1}}, ∀ j ∈ J, ∀ s ∈ S ∖ {0}
- Machine non-overlap (k precedes j unless y_{j,k,i} = 1): x_{j,i} − x_{k,i} + M · y_{j,k,i} ≥ p_{k,i}, ∀ j, k ∈ J (k ≠ j), ∀ i ∈ I
- Machine non-overlap (j precedes k when y_{j,k,i} = 1): −x_{j,i} + x_{k,i} − M · y_{j,k,i} ≥ p_{j,i} − M, ∀ j, k ∈ J (k ≠ j), ∀ i ∈ I
- Makespan completion bound: C − x_{j, μ_{j,|I|−1}} ≥ p_{j, μ_{j,|I|−1}}, ∀ j ∈ J
