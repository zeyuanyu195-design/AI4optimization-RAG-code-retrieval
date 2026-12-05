Sets
- P: candidate assembly plants (data/plants.csv: plant)
- S: retail stores (data/stores.csv: store)

Parameters
- K_p: maximum supply capacity of plant p ∈ P when open (data/plants.csv: capacity)
- f_p: fixed cost of opening and operating plant p ∈ P (data/plants.csv: fixed_cost)
- d_s: unit demand at retail store s ∈ S (data/stores.csv: demand)
- c_{p,s}: unit shipping cost from plant p ∈ P to store s ∈ S (data/shipping_costs.csv: unit_cost)

Variables
- x_{p,s} ≥ 0, integer: computer units shipped from plant p to store s, ∀ p ∈ P, s ∈ S
- y_p ∈ {0, 1}, binary: 1 if plant p is opened, 0 otherwise, ∀ p ∈ P

Objective
- min Σ_{p∈P} Σ_{s∈S} c_{p,s} · x_{p,s} + Σ_{p∈P} f_p · y_p

Constraints
- Plant capacity and opening link: Σ_{s∈S} x_{p,s} − K_p · y_p ≤ 0, ∀ p ∈ P
- Store demand satisfaction: Σ_{p∈P} x_{p,s} ≥ d_s, ∀ s ∈ S
