Sets
- I = {1, ..., n}: customer nodes, where n = num_customers (data/instance.json: customers).
- I_0 = {0} union I: all nodes including depot 0 (data/instance.json: depot).
- A = {(i, j) in I_0 x I_0 : i != j, a_i + tau_ij <= b_j, and (i = 0 or j = 0 or q_i + q_j <= Q)}: feasible directed arcs.

Parameters
- Q: vehicle capacity (vehicle_capacity).
- q_i, a_i, b_i, sigma_i: demand, ready time, due date, and service time at node i in I_0 (depot and customers[]).
- d_ij: base travel time from i to j (distance_matrix[i][j]); fold flag phi = travel_time_includes_service_time.
- tau_ij = max(d_ij + (0 if phi else sigma_i), a_j - b_i): effective travel time for i != j in I_0.
- T_ij = b_i - a_j: time-window big-M parameter for i != j in I.

Variables
- x_ij in {0, 1}: 1 if a vehicle traverses arc (i, j), for all (i, j) in A.
- t_i in [a_i, b_i], continuous: vehicle departure time from customer i, for all i in I.
- y_i in [q_i, Q], continuous: cumulative load aboard the vehicle upon departing customer i, for all i in I.

Objective
- Minimize total number of dispatched vehicles:
  min sum_{j in I: (0, j) in A} x_{0,j}

Constraints
- Single visit per customer:
  sum_{j in I_0: (i, j) in A} x_ij = 1, for all i in I
- Route flow conservation:
  sum_{j in I_0: (i, j) in A} x_ij - sum_{j in I_0: (j, i) in A} x_ji = 0, for all i in I_0
- Departure-time propagation along customer arcs:
  t_j - t_i - (tau_ij + T_ij) * x_ij >= -T_ij, for all i != j in I with (i, j) in A
- Cumulative-load propagation between customers (with x_ij = 0 when (i, j) not in A):
  y_j - y_i - Q * x_ij >= q_j - Q, for all i != j in I
