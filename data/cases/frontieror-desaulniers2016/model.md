Sets
- N = {1, ..., n}: customers (`instance.json`: `num_customers`); V = {0} U N: depot 0 and all customers
- P = {1, ..., T}: planning periods (`num_periods`)
- K = {0, ..., m - 1}: homogeneous vehicles (`num_vehicles`)

Parameters (from `data/instance.json`)
- Q: vehicle load capacity (`vehicle_capacity`)
- c_{i,j}: travel cost from i in V to j in V, i != j (`distance_matrix[i][j]`)
- h_i: end-of-period unit holding cost at location i in V (`holding_costs[i]`)
- d_{0,p}: depot production in period p in P (`supplier_production[p - 1]`)
- d_{i,p}: demand of customer i in N in period p in P (`customer_demands[i - 1][p - 1]`)
- C_i: inventory capacity at location i in V (`inventory_capacities[i]`)
- I^0_i: initial inventory at location i in V (`initial_inventories[i]`)

Variables
- x_{i,j,p,k} in {0, 1}, binary: 1 if vehicle k in K traverses arc (i, j) (i != j in V) in period p in P
- z_{i,p,k} in {0, 1}, binary: 1 if vehicle k in K visits customer i in N in period p in P
- q_{i,p,k} >= 0, continuous: quantity delivered to customer i in N by vehicle k in K in period p in P
- I_{i,p} >= 0, continuous: ending inventory at location i in V in period p in P
- 0 <= u_{i,p,k} <= Q, continuous: cumulative load MTZ variable for customer i in N, period p in P, vehicle k in K
- 0 <= o_{i,p,k} <= n, continuous: visit-order MTZ variable for customer i in N, period p in P, vehicle k in K

Objective
- Minimize total routing cost plus depot and customer holding costs:
  min sum_{p in P} sum_{k in K} sum_{i in V} sum_{j in V: j != i} c_{i,j} * x_{i,j,p,k} + sum_{p in P} sum_{i in V} h_i * I_{i,p}

Constraints
- Depot inventory balance (with I_{0,0} = I^0_0): I_{0,p} - I_{0,p-1} + sum_{i in N} sum_{k in K} q_{i,p,k} = d_{0,p}, for all p in P
- Customer inventory balance (with I_{i,0} = I^0_i): I_{i,p} - I_{i,p-1} - sum_{k in K} q_{i,p,k} = -d_{i,p}, for all i in N, p in P
- Maximum-level replenishment and depot capacity: I_{i,p-1} + sum_{k in K} q_{i,p,k} <= C_i for all i in N, p in P; I_{0,p} <= C_0 for all p in P
- Visit-delivery linking and single visit: q_{i,p,k} - C_i * z_{i,p,k} <= 0 for all i in N, p in P, k in K; sum_{k in K} z_{i,p,k} <= 1 for all i in N, p in P
- Customer degree conservation: sum_{j in V: j != i} x_{j,i,p,k} - z_{i,p,k} = 0 and sum_{j in V: j != i} x_{i,j,p,k} - z_{i,p,k} = 0, for all i in N, p in P, k in K
- Depot tour and vehicle capacity: sum_{j in N} x_{0,j,p,k} <= 1, sum_{j in N} (x_{0,j,p,k} - x_{j,0,p,k}) = 0, and sum_{i in N} q_{i,p,k} <= Q, for all p in P, k in K
- Fleet symmetry breaking: sum_{j in N} (x_{0,j,p,k} - x_{0,j,p,k+1}) >= 0, for all p in P, k in {0, ..., m - 2}
- Load MTZ subtour elimination: q_{i,p,k} - u_{i,p,k} <= 0 for all i in N, p in P, k in K; u_{i,p,k} - u_{j,p,k} + Q * x_{i,j,p,k} + q_{j,p,k} <= Q for all p in P, k in K, i != j in N
- Visit-order connectivity: o_{i,p,k} - z_{i,p,k} >= 0 and o_{i,p,k} - n * z_{i,p,k} <= 0 for all i in N, p in P, k in K; o_{i,p,k} - o_{j,p,k} + (n + 1) * x_{i,j,p,k} <= n for all p in P, k in K, i != j in N
