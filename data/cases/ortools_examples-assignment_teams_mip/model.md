Sets
- W: workers (data/workers.csv: worker)
- T: tasks (data/tasks.csv: task)
- K: worker teams (distinct team values in data/workers.csv: team)
- W_k ⊆ W: subset of workers belonging to team k ∈ K (data/workers.csv: worker where team = k)

Parameters
- c_{w,t}: cost of assigning worker w ∈ W to task t ∈ T (data/costs.csv: cost)
- M_team: maximum total number of tasks assigned to any team (data/parameters.csv: team_max)

Variables
- x_{w,t} ∈ {0, 1}: 1 if worker w is assigned to task t, ∀ w ∈ W, t ∈ T

Objective
- min Σ_{w∈W} Σ_{t∈T} c_{w,t} · x_{w,t}

Constraints
- Worker capacity: Σ_{t∈T} x_{w,t} ≤ 1, ∀ w ∈ W
- Task coverage: Σ_{w∈W} x_{w,t} = 1, ∀ t ∈ T
- Team task limit: Σ_{w∈W_k} Σ_{t∈T} x_{w,t} ≤ M_team, ∀ k ∈ K
