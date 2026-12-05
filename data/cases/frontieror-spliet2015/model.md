Sets
- V' = {1, ..., n}: customers (instance.json: num_customers, customers[].id)
- V = {0} U V' U {n+1}: locations with starting depot 0 and ending depot n+1
- A = {(0, j) : j in V'} U {(i, j) : i, j in V', i != j} U {(i, n+1) : i in V'}: directed routing arcs
- Omega = {0, ..., |Omega|-1}: demand scenarios (scenarios)

Parameters (from data/instance.json)
- Q: vehicle capacity (vehicle_capacity)
- p_omega: occurrence probability of scenario omega in Omega (scenarios[].probability)
- d_v^omega: demand of customer v in V' in scenario omega in Omega (scenarios[omega].demands)
- [s_v, e_v]: exogenous_time_window of v in V (with [s_{n+1}, e_{n+1}] = [s_0, e_0])
- w_v: endogenous_time_window_width of customer v in V'
- c_{ij} = t_{ij}: travel cost and travel time on arc (i, j) in A (distance_matrix[i][j])
- M_{ij} = max(0, e_i + t_{ij} - s_j): big-M time-propagation constant for arc (i, j) in A

Variables
- y_v continuous, s_v <= y_v <= e_v - w_v: first-stage endogenous time window start for customer v in V'
- z_{ij}^omega in {0, 1}: 1 if arc (i, j) in A is traversed in scenario omega in Omega
- t_v^omega continuous, s_v <= t_v^omega <= e_v: service/arrival time at location v in V in scenario omega in Omega
- u_v^omega continuous, d_v^omega <= u_v^omega <= Q: cumulative route load upon serving customer v in V' in scenario omega in Omega

Objective
- Minimize expected total routing cost across scenarios:
  min sum_{omega in Omega} p_omega * sum_{(i,j) in A} c_{ij} * z_{ij}^omega

Constraints
- Customer visit degree: sum_{(i,v) in A} z_{iv}^omega = 1 and sum_{(v,j) in A} z_{vj}^omega = 1, for all v in V', omega in Omega
- Depot vehicle balance: sum_{j in V'} z_{0j}^omega - sum_{i in V'} z_{i,n+1}^omega = 0, for all omega in Omega
- Travel-time precedence: t_i^omega - t_j^omega + M_{ij} * z_{ij}^omega <= M_{ij} - t_{ij}, for all (i, j) in A, omega in Omega
- Capacity and subtour propagation: u_i^omega - u_j^omega + Q * z_{ij}^omega <= Q - d_j^omega, for all i, j in V' (i != j), omega in Omega
- Endogenous time window coupling: y_v - t_v^omega <= 0 and t_v^omega - y_v <= w_v, for all v in V', omega in Omega
