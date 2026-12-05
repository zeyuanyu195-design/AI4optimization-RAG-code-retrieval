Sets
- I = {0, ..., m - 1}: production-warehouse facilities (`instance.json`: `parameters.num_facilities`)
- J = {0, ..., n - 1}: customers (`parameters.num_customers`)
- P = {0, ..., T - 1}: planning periods (`parameters.num_periods`)

Parameters (from `data/instance.json`)
- sigma_t >= 0: seasonal demand multiplier in period t in P (`seasonal_factors[t]`)
- d_j >= 0: base demand of customer j in J (`demands[j]`)
- b_{i,t} >= 0: production capacity of facility i in I in period t in P (`capacities[i][t]`)
- h_{i,t} >= 0: unit ending-inventory holding cost at facility i in I in period t in P (`holding_costs[i][t]`)
- c_{i,j,t} >= 0: cost of supplying customer j in J from facility i in I in period t in P (`transportation_costs[i][j][t]`)

Variables
- x_{i,j} in {0, 1}, binary: 1 if customer j in J is permanently assigned to facility i in I, 0 otherwise
- I_{i,t} >= 0, continuous: ending inventory held at facility i in I in period t in P

Objective
- Minimize total horizon supply cost plus multiperiod inventory holding cost:
  min sum_{i in I} sum_{j in J} (sum_{t in P} c_{i,j,t}) * x_{i,j} + sum_{i in I} sum_{t in P} h_{i,t} * I_{i,t}

Constraints
- Facility capacity and inventory balance (with I_{i,-1} = 0):
  sigma_t * sum_{j in J} d_j * x_{i,j} + I_{i,t} - I_{i,t-1} <= b_{i,t}, for all i in I, t in P
- Single-sourcing customer assignment:
  sum_{i in I} x_{i,j} = 1, for all j in J
