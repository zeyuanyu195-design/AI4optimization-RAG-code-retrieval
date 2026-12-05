Sets
- L: finished sponge roll lengths (data/demands.csv: roll_length)
- P: predefined cutting patterns (data/patterns.csv: pattern)

Parameters
- d_l: minimum required quantity of finished roll length l ∈ L (data/demands.csv: demand)
- a_{l,p}: number of finished rolls of length l ∈ L yielded by one stock roll cut with pattern p ∈ P (data/patterns.csv: yield_count)
- c: cost per standard stock roll used (data/parameters.csv: stock_roll_cost)

Variables
- x_p ≥ 0, integer: number of stock sponge rolls cut using pattern p, ∀ p ∈ P

Objective
- min Σ_{p∈P} c · x_p

Constraints
- Finished roll demand satisfaction: Σ_{p∈P} a_{l,p} · x_p ≥ d_l, ∀ l ∈ L
