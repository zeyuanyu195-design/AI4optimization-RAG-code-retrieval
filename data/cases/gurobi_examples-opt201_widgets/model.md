Sets
- P: widget production facilities (data/facilities.csv: production)
- D: regional distribution hubs (data/hubs.csv: distribution)

Parameters
- m_p: maximum widget output of facility p ∈ P (data/facilities.csv: max_production)
- n_d: widget demand at distribution hub d ∈ D (data/hubs.csv: demand)
- c_{p,d}: unit shipping cost from facility p ∈ P to hub d ∈ D (data/cost.csv: cost)
- α: minimum required production utilization fraction (data/parameters.csv: min_prod_fraction)
- C: minimum positive shipment threshold per active lane (data/parameters.csv: min_shipment)

Variables
- x_{p,d} ≥ 0, continuous: widgets produced at facility p and shipped to hub d, ∀ p ∈ P, d ∈ D
- z_{p,d} ∈ {0, 1}, binary: 1 if lane (p, d) ships zero widgets and 0 if lane (p, d) ships at least C widgets, ∀ p ∈ P, d ∈ D

Objective
- min Σ_{p∈P} Σ_{d∈D} c_{p,d} · x_{p,d}

Constraints
- Maximum facility output: Σ_{d∈D} x_{p,d} ≤ m_p, ∀ p ∈ P
- Minimum facility output: Σ_{d∈D} x_{p,d} ≥ α · m_p, ∀ p ∈ P
- Hub demand satisfaction: Σ_{p∈P} x_{p,d} ≥ n_d, ∀ d ∈ D
- Disjunctive lane upper bound: x_{p,d} + m_p · z_{p,d} ≤ m_p, ∀ p ∈ P, d ∈ D
- Disjunctive minimum shipment lot size: x_{p,d} + C · z_{p,d} ≥ C, ∀ p ∈ P, d ∈ D
