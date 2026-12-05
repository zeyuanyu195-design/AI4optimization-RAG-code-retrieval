Sets
- A: production activities (data/activities.csv: activity)
- P: output products (data/products.csv: product)

Parameters
- cost_j > 0: operating cost per unit level of activity j (data/activities.csv: unit_cost), ∀ j ∈ A
- demand_i ≥ 0: required minimum demand for product i (data/products.csv: demand), ∀ i ∈ P
- io_{i,j} ≥ 0: units of product i produced per unit level of activity j (data/io_coefficients.csv: output_per_unit), ∀ i ∈ P, j ∈ A

Variables
- Level_j ≥ 0, continuous: operating level of activity j, ∀ j ∈ A

Objective
- min Σ_{j ∈ A} cost_j · Level_j

Constraints
- Product demand satisfaction: Σ_{j ∈ A} io_{i,j} · Level_j ≥ demand_i, ∀ i ∈ P
