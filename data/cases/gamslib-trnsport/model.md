Sets
- I: canning plants (data/plants.csv: plant)
- J: markets (data/markets.csv: market)

Parameters
- a_i: capacity of plant i in cases (plants.csv: capacity)
- b_j: demand of market j in cases (markets.csv: demand)
- d_ij: distance from plant i to market j in thousand miles (distances.csv)
- f: freight in dollars per case per thousand miles (parameters.csv)
- c_ij = f · d_ij / 1000: cost in thousand dollars per case shipped

Variables
- x_ij ≥ 0, continuous: cases shipped from plant i to market j, ∀ i ∈ I, j ∈ J

Objective
- min Σ_{i∈I} Σ_{j∈J} c_ij · x_ij

Constraints
- Supply: Σ_{j∈J} x_ij ≤ a_i, ∀ i ∈ I
- Demand: Σ_{i∈I} x_ij ≥ b_j, ∀ j ∈ J
