Sets
- P: pasta varieties (data/products.csv: product)
- R: internal raw-material resources (data/resources.csv: resource)

Parameters
- d_p: customer demand for pasta variety p (data/products.csv: demand)
- c^in_p: unit in-house production cost for variety p (data/products.csv: inside_cost)
- c^out_p: unit external production cost for variety p (data/products.csv: outside_cost)
- b_r: available capacity of internal resource r (data/resources.csv: capacity)
- a_{p,r}: consumption of resource r per unit of variety p produced in-house (data/consumptions.csv: consumption)

Variables
- x^in_p ≥ 0, continuous: quantity of pasta variety p produced in-house, ∀ p ∈ P
- x^out_p ≥ 0, continuous: quantity of pasta variety p produced externally, ∀ p ∈ P

Objective
- min Σ_{p∈P} (c^in_p · x^in_p + c^out_p · x^out_p)

Constraints
- Demand satisfaction: x^in_p + x^out_p ≥ d_p, ∀ p ∈ P
- Internal resource capacity: Σ_{p∈P} a_{p,r} · x^in_p ≤ b_r, ∀ r ∈ R
