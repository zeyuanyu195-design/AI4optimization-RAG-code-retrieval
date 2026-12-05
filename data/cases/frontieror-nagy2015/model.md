Sets
- D = {0}: single depot (instance.json: depot.id)
- L = {1, ..., n}: linehaul (delivery) customer nodes (num_customers, customers[].id)
- B = {n+1, ..., 2n}: co-located backhaul (pickup) customer nodes, where n+i corresponds to i in L
- LB = L U B: all expanded customer nodes; V = D U LB: all expanded vertices

Parameters (from data/instance.json)
- C: vehicle capacity (vehicle_capacity)
- q_j: delivery_demand of customer j for j in L, pickup_demand of customer j-n for j in B, and q_0 = 0 (customers)
- d_{ij}: expanded travel distance for i, j in V, inherited from distance_matrix by mapping each node in B to its original customer in L, except d_{i,n+i} = d_{n+i,i} = 0 for all i in L
- K_L = ceil((sum_{j in L} q_j) / C), K_B = ceil((sum_{j in B} q_j) / C): minimum fleet bounds from total delivery and pickup demands

Variables
- x_{ij} in {0, 1}: 1 if a vehicle traverses arc (i, j), for all i, j in V
- R_{ij} >= 0, continuous: delivery load carried on arc (i, j), for all i, j in V
- P_{ij} >= 0, continuous: pickup load carried on arc (i, j), for all i, j in V

Objective
- Minimize total travel distance:
  min sum_{i in V} sum_{j in V} d_{ij} * x_{ij}

Constraints
- Customer in-degree and out-degree: sum_{i in V} x_{ij} = 1 and sum_{i in V} x_{ji} = 1, for all j in LB
- Delivery flow conservation: sum_{i in V} R_{ij} - sum_{i in V} R_{ji} = q_j for all j in L, and sum_{i in V} R_{ij} - sum_{i in V} R_{ji} = 0 for all j in B
- Pickup flow conservation: sum_{i in V} P_{ij} - sum_{i in V} P_{ji} = 0 for all j in L, and sum_{i in V} P_{ij} - sum_{i in V} P_{ji} = -q_j for all j in B
- Depot boundary loads: sum_{j in LB} P_{0j} = 0 and sum_{i in LB} R_{i0} = 0
- Arc capacity: R_{ij} + P_{ij} - C * x_{ij} <= 0, for all i, j in V
- Valid cuts and depot balance: x_{ii} = 0 for all i in V; x_{n+i,i} = 0 for all i in L; sum_{j in LB} x_{0j} >= K_L; sum_{j in LB} x_{0j} >= K_B; x_{ij} + x_{ji} <= 1 for all i, j in LB with i < j; sum_{j in LB} x_{0j} - sum_{j in LB} x_{j0} = 0
