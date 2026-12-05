Sets
- V = {1, ..., n}: cities (`instance.json`: `n`), with depot d in V (`depot`) and non-depot cities V_0 = V \ {d}
- E = {(i, j) : i, j in V, i < j}: undirected edges (`travel_times` keys); A = {(i, j), (j, i) : (i, j) in E}: bidirected arcs for connectivity flow
- delta(v) = {e in E : v in e}: undirected edges incident to v in V; N(v) = {u in V : (min(u, v), max(u, v)) in E}: neighbors of v in V

Parameters (from `data/instance.json`)
- p_v >= 0: prize collected when city v in V is visited (`prizes[str(v)]`)
- t_e >= 0: symmetric travel time of edge e = (i, j) in E (`travel_times["(i,j)"]`)
- t_0 > 0: maximum allowed total tour travel time (`t0`)

Variables
- x_e in {0, 1}, binary: 1 if undirected edge e in E is traversed in the tour, 0 otherwise
- y_v in {0, 1}, binary: 1 if city v in V is visited, 0 otherwise
- 0 <= f_{u,v} <= n - 1, continuous: depot-rooted connectivity flow on directed arc (u, v) in A

Objective
- Maximize total prize collected across visited cities:
  max sum_{v in V} p_v * y_v

Constraints
- Travel time budget: sum_{e in E} t_e * x_e <= t_0
- Node degree equations: sum_{e in delta(v)} x_e - 2 * y_v = 0, for all v in V
- Depot inclusion: y_d = 1
- Edge-visit logical linking: x_e - y_v <= 0, for all v in V_0, e in delta(v)
- Connectivity flow conservation: sum_{u in N(v)} f_{u,v} - sum_{u in N(v)} f_{v,u} - y_v = 0, for all v in V_0
- Edge flow capacity coupling: f_{i,j} + f_{j,i} - (n - 1) * x_{i,j} <= 0, for all (i, j) in E
