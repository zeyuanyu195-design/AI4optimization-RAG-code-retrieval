Sets
- I: customers appearing in demand records (data/demands.csv: customer)
- K: demanded commodities appearing in demand records (data/demands.csv: commodity)
- J: production facilities (data/facilities.csv: facility)
- K_all: all catalog commodities (data/commodities.csv: commodity)
- P subseteq J x K_all: eligible facility-commodity production pairs (data/facility_products.csv: facility, commodity)
- A = {(i, j, k) : i in I, (j, k) in P}: valid customer-facility-commodity shipment triples

Parameters
- d_{i,k}: demand of customer i for commodity k, for i in I, k in K (data/demands.csv: demand)
- M_j: total shipment capacity of facility j, for j in J (data/facilities.csv: capacity)
- w_k: unit weight of commodity k, for k in K_all (data/commodities.csv: weight)
- b_{i,j}: base transport cost between customer i and facility j (data/shipping_costs.csv: base_cost)
- c_{i,j,k} = b_{i,j} * w_k: unit transportation cost on triple (i, j, k) in A

Variables
- x_{i,j,k} >= 0, continuous: units of commodity k shipped from facility j to customer i, for all (i, j, k) in A

Objective
- min sum_{(i,j,k) in A} c_{i,j,k} * x_{i,j,k}

Constraints
- Customer demand satisfaction: sum_{j in J : (i,j,k) in A} x_{i,j,k} = d_{i,k}, for all i in I, k in K
- Facility capacity limit: sum_{(i,k) : (i,j,k) in A} x_{i,j,k} <= M_j, for all j in J
