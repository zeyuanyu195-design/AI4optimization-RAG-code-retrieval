Sets
- D: desk styles (data/desks.csv: desk)
- S: workshop departments (data/shops.csv: shop)

Parameters
- p_d: unit profit (price) per desk of style d in dollars (data/desks.csv: price)
- c_s: available labor capacity in shop s in man-hours (data/shops.csv: capacity)
- a_{s,d}: labor required in shop s per desk of style d in man-hours (data/labor.csv: hours)

Variables
- mix_d ≥ 0, continuous: number of desks of style d manufactured, ∀ d ∈ D

Objective
- max Σ_{d∈D} p_d · mix_d

Constraints
- Shop labor capacity: Σ_{d∈D} a_{s,d} · mix_d ≤ c_s, ∀ s ∈ S
