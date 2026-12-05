Sets
- I: supermarket customer locations (data/customers.csv: customer)
- J: candidate warehouse facility locations (data/facilities.csv: facility)

Parameters
- (x^C_i, y^C_i): planar coordinates of customer i (customers.csv: x_coord, y_coord)
- (x^F_j, y^F_j): planar coordinates of candidate facility j (facilities.csv: x_coord, y_coord)
- f_j: fixed construction cost of facility j in millions of GBP (facilities.csv: setup_cost)
- α: shipping cost per unit of Euclidean distance in millions of GBP (parameters.csv: cost_per_mile)
- d_{i,j} = sqrt((x^C_i − x^F_j)^2 + (y^C_i − y^F_j)^2): Euclidean distance between customer i and facility j
- c_{i,j} = α · d_{i,j}: shipping cost for supplying 100% of customer i from facility j

Variables
- select_j ∈ {0, 1}: 1 if a warehouse is built at candidate location j, 0 otherwise, ∀ j ∈ J
- 0 ≤ assign_{i,j} ≤ 1, continuous: fraction of customer i's supply shipped from facility j, ∀ i ∈ I, j ∈ J

Objective
- min Σ_{j∈J} f_j · select_j + Σ_{i∈I} Σ_{j∈J} c_{i,j} · assign_{i,j}

Constraints
- Demand fulfillment: Σ_{j∈J} assign_{i,j} = 1, ∀ i ∈ I
- Shipping only from built facilities: assign_{i,j} ≤ select_j, ∀ i ∈ I, j ∈ J
