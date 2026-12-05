Sets
- I: aircraft types (data/aircraft.csv: aircraft_type)
- J: routes (data/routes.csv: route)
- A ⊆ I × J: compatible (aircraft_type, route) pairs (data/aircraft_routes.csv: aircraft_type, route)
- S: route demand scenarios (j, h) (data/demand_scenarios.csv: route, state)

Parameters
- aa_i: available aircraft of type i (aircraft.csv: available)
- k_j: lost-revenue cost per unit bumped on route j, in $1000 per 100 passengers (routes.csv: bumping_cost_per_unit)
- c_ij: operating cost per aircraft of type i on route j, in $1000 (aircraft_routes.csv: cost_per_aircraft), ∀ (i, j) ∈ A
- p_ij: passenger capacity per aircraft of type i on route j, in 100 passengers (aircraft_routes.csv: passenger_capacity), ∀ (i, j) ∈ A
- dd_jh: passenger demand on route j in state h, in 100 passengers (demand_scenarios.csv: demand), ∀ (j, h) ∈ S
- λ_jh: probability of demand state h on route j (demand_scenarios.csv: probability), ∀ (j, h) ∈ S

Variables
- x_ij ≥ 0, continuous: number of aircraft of type i assigned to route j, ∀ (i, j) ∈ A
- y_jh ≥ 0, continuous: passenger units (100s) boarded on route j in state h, ∀ (j, h) ∈ S
- b_jh ≥ 0, continuous: passenger units (100s) bumped on route j in state h, ∀ (j, h) ∈ S

Objective
- min Σ_{(i,j)∈A} c_ij · x_ij + Σ_{(j,h)∈S} k_j · λ_jh · b_jh

Constraints
- Fleet availability: Σ_{j:(i,j)∈A} x_ij ≤ aa_i, ∀ i ∈ I
- Route capacity in state: y_jh − Σ_{i:(i,j)∈A} p_ij · x_ij ≤ 0, ∀ (j, h) ∈ S
- Demand balance in state: y_jh + b_jh = dd_jh, ∀ (j, h) ∈ S
