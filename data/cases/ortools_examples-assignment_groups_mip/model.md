Sets
- W: workers (data/workers.csv: worker)
- T: tasks (data/tasks.csv: task)
- G: worker groups (distinct group values in data/allowed_pairs.csv: group)
- P_g: allowed pair indices within group g ∈ G (data/allowed_pairs.csv: pair_index)

Parameters
- c_{w,t}: cost of assigning worker w ∈ W to task t ∈ T (data/costs.csv: cost)
- a_{g,k}, b_{g,k} ∈ W: first and second workers of allowed pair k ∈ P_g in group g ∈ G (data/allowed_pairs.csv: worker_a, worker_b)

Variables
- x_{w,t} ∈ {0, 1}: 1 if worker w is assigned to task t, ∀ w ∈ W, t ∈ T
- y_w ∈ {0, 1}: 1 if worker w is assigned to any task, ∀ w ∈ W
- p_{g,k} ∈ {0, 1}: 1 if both workers a_{g,k} and b_{g,k} in allowed pair (g, k) are active, ∀ g ∈ G, k ∈ P_g

Objective
- min Σ_{w∈W} Σ_{t∈T} c_{w,t} · x_{w,t}

Constraints
- Worker capacity: Σ_{t∈T} x_{w,t} ≤ 1, ∀ w ∈ W
- Task coverage: Σ_{w∈W} x_{w,t} = 1, ∀ t ∈ T
- Worker activity link: y_w - Σ_{t∈T} x_{w,t} = 0, ∀ w ∈ W
- Pair conjunction lower bound: y_{a_{g,k}} + y_{b_{g,k}} - 2 p_{g,k} ≥ 0, ∀ g ∈ G, k ∈ P_g
- Pair conjunction upper bound: y_{a_{g,k}} + y_{b_{g,k}} - 2 p_{g,k} ≤ 1, ∀ g ∈ G, k ∈ P_g
- Group pair selection: Σ_{k∈P_g} p_{g,k} = 1, ∀ g ∈ G
