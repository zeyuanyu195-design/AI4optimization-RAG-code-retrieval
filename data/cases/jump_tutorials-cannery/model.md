Sets
- P: production plants (data/plants.csv: plant)
- M: regional markets (data/markets.csv: market)

Parameters
- c_p: supply capacity of plant p in cases (data/plants.csv: capacity)
- d_m: demand of market m in cases (data/markets.csv: demand)
- t_{p,m}: shipping cost per case from plant p to market m (data/distances.csv: shipping_cost)

Variables
- x_{p,m} ≥ 0, continuous: cases of cans shipped from plant p to market m, ∀ p ∈ P, m ∈ M

Objective
- min Σ_{p∈P} Σ_{m∈M} t_{p,m} · x_{p,m}

Constraints
- Plant capacity: Σ_{m∈M} x_{p,m} ≤ c_p, ∀ p ∈ P
- Market demand: Σ_{p∈P} x_{p,m} ≥ d_m, ∀ m ∈ M
