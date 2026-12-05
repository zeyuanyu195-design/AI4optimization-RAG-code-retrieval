Sets
- I: aircraft types (data/aircraft.csv: aircraft_type)
- J: ordered passenger routes (data/routes.csv: route)
- IJ ⊆ I × J: compatible (aircraft_type, route) pairs (data/aircraft_routes.csv: aircraft_type, route)
- H_j: positive-probability demand states for route j (data/demand_distributions.csv: state where probability > 0)
- S = Π_{j∈J} H_j: enumerated joint demand scenarios s = (h_j)_{j∈J} across all routes

Parameters
- aa_i: available fleet of aircraft type i (data/aircraft.csv: available)
- k_j: lost-revenue penalty per hundred bumped passengers on route j, in $1000 (data/routes.csv: bumping_cost_per_unit)
- c_{i,j}: operating cost per aircraft of type i on route j, in $1000 (data/aircraft_routes.csv: cost_per_aircraft), ∀ (i, j) ∈ IJ
- p_{i,j}: passenger capacity per aircraft of type i on route j, in 100 passengers (data/aircraft_routes.csv: passenger_capacity), ∀ (i, j) ∈ IJ
- dd_{j,h}, λ_{j,h}: demand (in 100 passengers) and probability for route j in state h ∈ H_j (data/demand_distributions.csv: demand, probability)
- d_{j,s} = dd_{j,h_{s,j}}, prob_s = Π_{j∈J} λ_{j,h_{s,j}}: route demand and joint probability of scenario s ∈ S

Variables
- x_{i,j} ≥ 0, continuous: aircraft of type i assigned to route j, ∀ (i, j) ∈ IJ
- z_j ≥ 0, continuous: total passenger capacity allocated to route j (in 100s), ∀ j ∈ J
- bs_{j,s} ≥ 0, continuous: passenger units bumped on route j in joint scenario s (in 100s), ∀ j ∈ J, s ∈ S

Objective
- min Σ_{(i,j)∈IJ} c_{i,j} · x_{i,j} + Σ_{j∈J} Σ_{s∈S} k_j · prob_s · bs_{j,s}

Constraints
- Fleet availability: Σ_{j:(i,j)∈IJ} x_{i,j} ≤ aa_i, ∀ i ∈ I
- Route capacity definition: z_j − Σ_{i:(i,j)∈IJ} p_{i,j} · x_{i,j} = 0, ∀ j ∈ J
- Scenario demand shortfall: z_j + bs_{j,s} ≥ d_{j,s}, ∀ j ∈ J, s ∈ S
