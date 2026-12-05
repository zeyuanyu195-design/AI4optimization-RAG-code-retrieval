Sets
- V_0 = {1, ..., n}: customers (instance.json: num_customers, customers[].id); V = {0} U V_0: depot 0 and all customers
- A = {(i, j) in V x V : i != j}: directed arcs
- K = {0, 1, ..., Gamma}: deviation-budget levels up to Gamma (uncertainty_set.Gamma)

Parameters (from data/instance.json)
- m: exact number of vehicles used (num_vehicles)
- C: vehicle capacity (vehicle_capacity)
- Gamma: integer demand uncertainty budget (uncertainty_set.Gamma)
- d_bar_i, d_hat_i: nominal_demand and demand_deviation of customer i in V_0 (customers)
- c_{ij}: directed travel cost on arc (i, j) in A (distance_matrix)

Variables
- x_{ij} in {0, 1}: 1 if arc (i, j) in A is traversed by a vehicle
- u_{ig} continuous, with d_bar_i <= u_{i0} <= C and d_bar_i + d_hat_i <= u_{ig} <= C for g in K \ {0}: worst-case cumulative demand up to customer i in V_0 along its route when at most g visited customers deviate

Objective
- Minimize total route transportation cost:
  min sum_{(i,j) in A} c_{ij} * x_{ij}

Constraints
- Customer degree: sum_{i in V : i != j} x_{ij} = 1 for all j in V_0, and sum_{j in V : j != i} x_{ij} = 1 for all i in V_0
- Fleet size at depot: sum_{j in V_0} x_{0j} = m and sum_{i in V_0} x_{i0} = m
- Robust layered load propagation (no-deviation step): u_{ig} - u_{jg} + C * x_{ij} <= C - d_bar_j, for all i, j in V_0 (i != j), g in K
- Robust layered load propagation (deviation step): u_{i,g-1} - u_{jg} + C * x_{ij} <= C - d_bar_j - d_hat_j, for all i, j in V_0 (i != j), g in K \ {0}
- Two-customer subtour elimination: x_{ij} + x_{ji} <= 1, for all i, j in V_0 with i < j
