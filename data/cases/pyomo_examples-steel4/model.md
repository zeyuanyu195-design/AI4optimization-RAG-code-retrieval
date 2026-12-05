Sets
- P: steel products (data/products.csv: product)
- S: mill processing stages (data/stages.csv: stage)

Parameters
- profit_p: profit per ton of product p (data/products.csv: profit), ∀ p ∈ P
- commit_p ≥ 0: minimum weekly tonnage commitment for product p (data/products.csv: commit), ∀ p ∈ P
- market_p ≥ 0: maximum weekly market tonnage limit for product p (data/products.csv: market), ∀ p ∈ P
- avail_s ≥ 0: weekly operating hours available in stage s (data/stages.csv: available_hours), ∀ s ∈ S
- rate_{p,s} > 0: production rate (tons per hour) of product p in stage s (data/rates.csv: tons_per_hour), ∀ p ∈ P, s ∈ S

Variables
- commit_p ≤ Make_p ≤ market_p, continuous: tons of product p produced in the week, ∀ p ∈ P

Objective
- max Σ_{p ∈ P} profit_p · Make_p

Constraints
- Stage time limit: Σ_{p ∈ P} (1 / rate_{p,s}) · Make_p ≤ avail_s, ∀ s ∈ S
