Sets
- I: canning plants i ∈ I (data/plants.csv: plant)
- J: regional markets j ∈ J (data/markets.csv: market)

Parameters
- a_i: supply capacity of plant i in cases (data/plants.csv: capacity)
- b_j: demand requirement of market j in cases (data/markets.csv: demand)
- d_{ij}: distance between plant i and market j in thousand miles (data/distances.csv: distance_thousand_miles)
- f, γ_0, γ_1: parcel freight rate in dollars per case per thousand miles, charter base fee in thousand dollars, and charter distance rate in thousand dollars per thousand miles (data/parameters.csv: freight_per_case_per_thousand_miles, charter_base_fee, charter_rate_per_thousand_miles)
- c_{ij} = f · d_{ij} / 1000: parcel shipping cost in thousand dollars per case on route (i, j)
- K_{ij} = γ_0 + γ_1 · d_{ij}: flat chartered-truck fee in thousand dollars on route (i, j)
- M_{ij} = c_{ij} · a_i: upper bound on parcel shipping cost on route (i, j)

Variables
- x_{ij} ≥ 0, continuous: cases shipped from plant i to market j, ∀ i ∈ I, j ∈ J
- cost_{ij} ≥ 0, continuous: realized route shipping cost in thousand dollars (equal to min(c_{ij} · x_{ij}, K_{ij})), ∀ i ∈ I, j ∈ J
- y_{ij} ∈ {0, 1}, binary: 1 if route (i, j) selects flat-fee chartered truck pricing, 0 if parcel pricing, ∀ i ∈ I, j ∈ J

Objective
- min Σ_{i∈I} Σ_{j∈J} cost_{ij}

Constraints
- Plant supply limit: Σ_{j∈J} x_{ij} ≤ a_i, ∀ i ∈ I
- Market demand satisfaction: Σ_{i∈I} x_{ij} ≥ b_j, ∀ j ∈ J
- Parcel cost upper bound: cost_{ij} − c_{ij} · x_{ij} ≤ 0, ∀ i ∈ I, j ∈ J
- Charter fee upper bound: cost_{ij} ≤ K_{ij}, ∀ i ∈ I, j ∈ J
- Parcel mode lower bound: cost_{ij} − c_{ij} · x_{ij} + M_{ij} · y_{ij} ≥ 0, ∀ i ∈ I, j ∈ J
- Charter mode lower bound: cost_{ij} − K_{ij} · y_{ij} ≥ 0, ∀ i ∈ I, j ∈ J
