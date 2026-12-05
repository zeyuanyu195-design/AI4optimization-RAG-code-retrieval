Sets
- N = {1, ..., n}: customers (instance.json: num_customers, nodes[].id)
- V = {0} U N U {0'}: vertex set with depot origin 0 and depot destination 0' = n + 1
- A = {(0, j) : j in N} U {(i, j) : i, j in N, i != j} U {(i, 0') : i in N}: directed arcs

Parameters (from data/instance.json)
- m(i): matrix index mapping 0' -> 0 and i -> i for i in {0} U N
- t^T_{ij}, t^D_{ij}: truck and drone travel times on arc (i, j) in A (truck_travel_times[m(i)][m(j)], drone_travel_times[m(i)][m(j)])
- M = sum_{u=0..n} sum_{v=0..n} truck_travel_times[u][v]: big-M upper bound on tour completion time

Variables
- x^T_{ij}, x^D_{ij} in {0, 1}: 1 if the truck or drone traverses arc (i, j) in A
- y^T_i, y^D_i, y^C_i in {0, 1}: 1 if customer i in N is truck-only, drone-only, or combined
- a_i >= 0, continuous: synchronized arrival time at node i in V

Objective
- Minimize depot destination completion time:
  min a_{0'}

Constraints
- Truck routing and linking: sum_{(i,j) in A} x^T_{ij} - sum_{(j,i) in A} x^T_{ji} = 0 and sum_{(i,j) in A} x^T_{ij} - y^T_i - y^C_i = 0 for all i in N; sum_{j in N} x^T_{0j} = 1; sum_{i in N} x^T_{i0'} = 1
- Drone routing and linking: sum_{(i,j) in A} x^D_{ij} - sum_{(j,i) in A} x^D_{ji} = 0 and sum_{(i,j) in A} x^D_{ij} - y^D_i - y^C_i = 0 for all i in N; sum_{j in N} x^D_{0j} = 1; sum_{i in N} x^D_{i0'} = 1
- Customer mode partition: y^T_i + y^D_i + y^C_i = 1, for all i in N
- Arrival time propagation: a_i - a_j + M * x^T_{ij} <= M - t^T_{ij} and a_i - a_j + M * x^D_{ij} <= M - t^D_{ij}, for all (i, j) in A; a_0 = 0
- Single-customer drone sortie and depot-loop restrictions: x^D_{ij} + x^D_{ji} - y^C_i - y^C_j <= 0 for all i, j in N (i < j), and x^D_{0i} + x^D_{i0'} <= 1 for all i in N
- Makespan valid inequalities: sum_{(i,j) in A} t^T_{ij} * x^T_{ij} - a_{0'} <= 0 and sum_{(i,j) in A} t^D_{ij} * x^D_{ij} - a_{0'} <= 0
