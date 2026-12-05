Sets
- M: candidate facility locations (data/costs.csv: location)
- N: customers (data/customers.csv: customer)

Parameters
- d_j: demand of customer j (customers.csv: demand)
- c_ij: unit cost of serving customer j from location i (costs.csv: unit_cost)
- p: number of facilities to open (parameters.csv: num_facilities_to_open)

Variables
- x_ij ∈ [0, 1], continuous: fraction of customer j's demand served by location i, ∀ i ∈ M, j ∈ N
- y_i ∈ {0, 1}: 1 if a facility is opened at location i, ∀ i ∈ M

Objective
- min Σ_{i∈M} Σ_{j∈N} d_j · c_ij · x_ij

Constraints
- Demand: Σ_{i∈M} x_ij = 1, ∀ j ∈ N
- Facility count: Σ_{i∈M} y_i = p
- Open facility: x_ij ≤ y_i, ∀ i ∈ M, j ∈ N
