Sets
- P = {0, ..., |P|-1}: days in the cyclic planning horizon (instance.json: num_days)
- N: customers (customers[].id); O = {d} U N: depot d (depot.id) and customers
- S_n: offered schedules s for customer n in N (customers[].schedules)
- Π_n = {(p, l) : exists s in S_n containing part (visit_day = p, days_covered = l)}: distinct (day, coverage-length) schedule parts of customer n
- R^p: elementary routes r on day p in P satisfying capacity Q, customer and depot time windows, and minimum route duration <= D (enumerated via forward time/duration labeling)

Parameters (from data/instance.json)
- m, Q, D: daily fleet limit (num_vehicles), vehicle_capacity, and max_route_duration
- [a_o, b_o], sigma_o: time_window and service_time of location o in O (depot, customers)
- c_{uv} = sqrt((x_u - x_v)^2 + (y_u - y_v)^2), t_{uv} = c_{uv} + sigma_u: Euclidean travel cost and travel-plus-service time for u, v in O
- q_n^{p:l}: demand_per_visit of customer n's part (p, l) in Π_n (schedules[].parts)
- b_{ns}^{p:l} in {0, 1}: 1 if schedule s in S_n includes part (p, l)
- c_r: sum of Euclidean arc costs along feasible route r in R^p
- a_{rn}^{p:l} in {0, 1}: 1 if route r in R^p serves customer n with schedule part (p, l)
- Route duration check along sequence (d = o_0, o_1, ..., o_k, o_{k+1} = d): E_0^{time} = a_d, E_0^{dur} = 0, E_0^{help} = -b_d; for j = 1..k, E_j^{time} = max(a_{o_j}, E_{j-1}^{time} + t_{o_{j-1},o_j}) <= b_{o_j}, E_j^{dur} = max(E_{j-1}^{dur} + t_{o_{j-1},o_j}, E_{j-1}^{help} + a_{o_j}) <= D, E_j^{help} = max(E_{j-1}^{dur} + t_{o_{j-1},o_j} - b_{o_j}, E_{j-1}^{help}); at return, E_k^{time} + t_{o_k,d} <= b_d and max(E_k^{dur} + t_{o_k,d}, E_k^{help} + a_d) <= D, with sum_{j=1..k} q_{o_j}^{p:l_j} <= Q

Variables
- lambda_r^p in {0, 1}: 1 if feasible route r in R^p is performed on day p in P
- z_n^s in {0, 1}: 1 if schedule s in S_n is selected for customer n in N

Objective
- Minimize total routing distance across all days:
  min sum_{p in P} sum_{r in R^p} c_r * lambda_r^p

Constraints
- Schedule selection: sum_{s in S_n} z_n^s = 1, for all n in N
- Schedule-part to route linking: sum_{r in R^p} a_{rn}^{p:l} * lambda_r^p - sum_{s in S_n} b_{ns}^{p:l} * z_n^s = 0, for all n in N, (p, l) in Π_n
- Daily vehicle limit: sum_{r in R^p} lambda_r^p <= m, for all p in P
