Sets
- D = {0, ..., d - 1}: depot vertices (data/instance.json: d, depots).
- C = {d, ..., d + n - 1}: customer vertices shifted by d (data/instance.json: n, customers).
- V = D union C: all vertices; directed arcs (i, j) with i != j.
- L_i = {0, ..., |pattern_list_i| - 1}: feasible visit-pattern indices for customer i in C (customers[].pattern_list).
- K = {1, ..., m}: identical vehicles stationed at each depot (data/instance.json: m).
- P = {1, ..., t}: planning days (data/instance.json: t).
- S_sub = {S subseteq C : |S| >= 2}: customer subsets of size at least 2.

Parameters
- (X_i, Y_i): coordinates of vertex i in V (depots[].x, y and customers[].x, y).
- c_ij = sqrt((X_i - X_j)^2 + (Y_i - Y_j)^2): Euclidean travel cost and time for i != j in V.
- q_i: delivery demand at vertex i in V, with q_o = 0 for o in D (customers[].demand).
- tau_i: service duration at vertex i in V, with tau_o = 0 for o in D (customers[].service_duration).
- a_ipl in {0, 1}: 1 if day l in P belongs to pattern p in L_i of customer i in C, else 0 (customers[].pattern_list).
- Q: vehicle load capacity (vehicle_capacity).
- T: maximum daily route duration (route_duration_limit).

Variables
- y_ipo in {0, 1}: 1 if customer i in C is assigned to pattern p in L_i and depot o in D, for all i in C, p in L_i, o in D.
- x_ijklo in {0, 1}: 1 if vehicle k in K from depot o in D traverses arc (i, j) on day l in P, for all o in D, l in P, k in K, i != j in V.

Objective
- Minimize total routing cost:
  min sum_{o in D} sum_{l in P} sum_{k in K} sum_{i in V} sum_{j in V: j != i} c_ij * x_ijklo

Constraints
- Depot and pattern assignment:
  sum_{p in L_i} sum_{o in D} y_ipo = 1, for all i in C
- Daily customer visit consistency:
  sum_{k in K} sum_{j in V: j != i} x_ijklo - sum_{p in L_i} a_ipl * y_ipo = 0, for all i in C, o in D, l in P
- Single daily departure from home depot:
  sum_{j in V: j != o} x_ojklo <= 1, for all o in D, k in K, l in P
- No departures from non-home depots:
  sum_{j in V: j != i} x_ijklo = 0, for all o in D, i in D (i != o), k in K, l in P
- Route flow conservation:
  sum_{j in V: j != i} x_jiklo - sum_{j in V: j != i} x_ijklo = 0, for all i in V, o in D, k in K, l in P
- Vehicle load capacity:
  sum_{i in V} sum_{j in V: j != i} q_i * x_ijklo <= Q, for all o in D, k in K, l in P
- Route duration limit:
  sum_{i in V} sum_{j in V: j != i} (c_ij + tau_i) * x_ijklo <= T, for all o in D, k in K, l in P
- Customer subtour elimination:
  sum_{i in S} sum_{j in S: j != i} x_ijklo <= |S| - 1, for all S in S_sub, o in D, k in K, l in P
