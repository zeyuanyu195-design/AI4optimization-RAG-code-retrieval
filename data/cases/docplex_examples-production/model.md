Sets
- P: products (data/products.csv: product)
- R: internal raw-material resources (data/resources.csv: resource)

Parameters
- d_p: customer demand for product p (products.csv: demand)
- c^{in}_p, c^{out}_p: unit cost of inside and outside production for product p (products.csv: inside_cost, outside_cost)
- b_r: available capacity of resource r (resources.csv: capacity)
- a_{p,r}: units of resource r consumed per unit of inside production of product p (consumptions.csv: consumption)

Variables
- x^{in}_p ≥ 0, continuous: inside production quantity of product p, ∀ p ∈ P
- x^{out}_p ≥ 0, continuous: outside procurement quantity of product p, ∀ p ∈ P

Objective
- min Σ_{p∈P} (c^{in}_p · x^{in}_p + c^{out}_p · x^{out}_p)

Constraints
- Demand satisfaction: x^{in}_p + x^{out}_p ≥ d_p, ∀ p ∈ P
- Resource capacity: Σ_{p∈P} a_{p,r} · x^{in}_p ≤ b_r, ∀ r ∈ R
