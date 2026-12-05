Sets
- P = {1, ..., num_products}: alloy products (data/instance.json: parameters.num_products)
- T = {1, ..., num_periods}: planning periods, with final period T_end = num_periods (data/instance.json: parameters.num_periods)

Parameters
- C_i: per-period production capacity of product i (data/instance.json: parameters.capacities[i-1])
- d_{i,t}: demand of product i in period t (data/demand.csv: demand)
- c^{prod}_{i,t}, c^{setup}_{i,t}, c^{hold}_{i,t}, c^{back}_{i,t}: unit production, fixed setup, unit inventory holding, and unit backlog costs for product i in period t (data/costs.csv: production_cost, setup_cost, holding_cost, backlog_cost)

Variables
- x_{i,t} >= 0, continuous: quantity of product i produced in period t, for all i in P, t in T
- y_{i,t} in {0, 1}, binary: 1 if product i is set up in period t, for all i in P, t in T
- I_{i,t} >= 0, continuous: ending inventory of product i in period t, for all i in P, t in T
- B_{i,t} >= 0, continuous: ending backlog of product i in period t, for all i in P, t in T

Objective
- min sum_{i in P} sum_{t in T} (c^{prod}_{i,t} * x_{i,t} + c^{setup}_{i,t} * y_{i,t} + c^{hold}_{i,t} * I_{i,t} + c^{back}_{i,t} * B_{i,t})

Constraints
- Period-1 balance: x_{i,1} - I_{i,1} + B_{i,1} = d_{i,1}, for all i in P
- Multi-period balance: I_{i,t-1} - B_{i,t-1} + x_{i,t} - I_{i,t} + B_{i,t} = d_{i,t}, for all i in P, t in T \ {1}
- Setup capacity: x_{i,t} - C_i * y_{i,t} <= 0, for all i in P, t in T
- Single-item furnace: sum_{i in P} y_{i,t} <= 1, for all t in T
- Terminal clearance: I_{i,T_end} = 0 and B_{i,T_end} = 0, for all i in P
