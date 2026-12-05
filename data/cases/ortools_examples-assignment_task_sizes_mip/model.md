Sets
- W: workers (data/workers.csv: worker)
- T: tasks (data/tasks.csv: task)

Parameters
- s_t: workload size of task t ∈ T (data/tasks.csv: size)
- c_{w,t}: cost of assigning worker w ∈ W to task t ∈ T (data/costs.csv: cost)
- S_max: maximum total task size permitted for any worker (data/parameters.csv: total_size_max)

Variables
- x_{w,t} ∈ {0, 1}: 1 if worker w is assigned to task t, ∀ w ∈ W, t ∈ T

Objective
- min Σ_{w∈W} Σ_{t∈T} c_{w,t} · x_{w,t}

Constraints
- Worker workload capacity: Σ_{t∈T} s_t · x_{w,t} ≤ S_max, ∀ w ∈ W
- Task assignment: Σ_{w∈W} x_{w,t} = 1, ∀ t ∈ T
