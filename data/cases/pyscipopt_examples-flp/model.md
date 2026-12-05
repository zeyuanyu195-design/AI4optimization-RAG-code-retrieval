Sets
- I: customers (data/customers.csv: customer)
- J: candidate facilities (data/facilities.csv: facility)

Parameters
- d_i: demand of customer i, \forall i \in I (data/customers.csv: demand)
- M_j: supply capacity of facility j, \forall j \in J (data/facilities.csv: capacity)
- f_j: fixed cost of opening facility j, \forall j \in J (data/facilities.csv: fixed_cost)
- c_{ij}: unit shipping cost from facility j to customer i, \forall i \in I,\; j \in J (data/shipping_costs.csv: unit_cost)

Variables
- y_j \in \{0, 1\}, binary: 1 if facility j is opened, \forall j \in J
- x_{ij} \ge 0, continuous: quantity shipped from facility j to customer i, \forall i \in I,\; j \in J

Objective
- \min \sum_{j \in J} f_j \cdot y_j + \sum_{i \in I} \sum_{j \in J} c_{ij} \cdot x_{ij}

Constraints
- Customer demand satisfaction: \sum_{j \in J} x_{ij} = d_i, \forall i \in I
- Facility capacity limit: \sum_{i \in I} x_{ij} \le M_j \cdot y_j, \forall j \in J
- Disaggregated customer–facility linking: x_{ij} \le d_i \cdot y_j, \forall i \in I,\; j \in J
