Sets
- D: company departments (unique values of data/relocation_benefits.csv: department)
- C: candidate cities (unique values of data/relocation_benefits.csv: city)
- Q ⊆ D × C × D × C: interacting department-city placement quadruples (data/communication_costs.csv: dept1, city1, dept2, city2)

Parameters
- b_dc: annual relocation benefit in thousand dollars of locating department d at city c (relocation_benefits.csv: benefit)
- w_dcd'c': annual communication cost in thousand dollars when department d is at city c and department d' is at city c' (communication_costs.csv: communication_cost)
- M: maximum departments permitted in any single city (parameters.csv: max_departments_per_city)

Variables
- x_dc ∈ {0, 1}: 1 if department d is located at city c, ∀ d ∈ D, c ∈ C
- y_dcd'c' ∈ {0, 1}: 1 if department d is at city c and department d' is at city c', ∀ (d, c, d', c') ∈ Q

Objective
- max Σ_{d∈D} Σ_{c∈C} b_dc · x_dc − Σ_{(d,c,d',c')∈Q} w_dcd'c' · y_dcd'c'

Constraints
- Department assignment: Σ_{c∈C} x_dc = 1, ∀ d ∈ D
- City capacity limit: Σ_{d∈D} x_dc ≤ M, ∀ c ∈ C
- Pairwise co-location linearization:
  y_dcd'c' ≤ x_dc, ∀ (d, c, d', c') ∈ Q
  y_dcd'c' ≤ x_d'c', ∀ (d, c, d', c') ∈ Q
  x_dc + x_d'c' − y_dcd'c' ≤ 1, ∀ (d, c, d', c') ∈ Q
