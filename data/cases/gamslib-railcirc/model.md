Sets
- U: train unit types (data/train_unit_types.csv: unit_type)
- C = {first, second}: service classes
- E: station events (s, τ) = endpoints of the legs in data/trips.csv
- A^S: service arcs, one per distinct leg (from_station, departure) → (to_station, arrival)
- A^W: waiting arcs (s, τ_k) → (s, τ_{k+1}) between consecutive events of each station s
- A^O: overnight arcs (s, τ_last) → (s, τ_first), one per station
- A = A^S ∪ A^W ∪ A^O; δ⁻(v), δ⁺(v): arcs entering / leaving event v

Parameters
- D_ac: demand of class c on service arc a, summed over trains (trips.csv: first_class_demand, second_class_demand)
- q_uc: seats of class c in a unit of type u (train_unit_types.csv: first_class_seats, second_class_seats)
- n_u: cars per unit; κ_u: cost per unit (train_unit_types.csv: cars, cost)
- N^max: maximum cars on a service arc (parameters.csv: max_cars_per_trip)

Variables
- f_ua ∈ ℤ, f_ua ≥ 0: number of units of type u on arc a, ∀ u ∈ U, a ∈ A

Objective
- min Σ_{u∈U} Σ_{a∈A^O} κ_u · f_ua

Constraints
- Circulation: Σ_{a∈δ⁻(v)} f_ua = Σ_{a∈δ⁺(v)} f_ua, ∀ u ∈ U, v ∈ E
- Seat demand: Σ_{u∈U} q_uc · f_ua ≥ D_ac, ∀ a ∈ A^S, c ∈ C
- Train length: Σ_{u∈U} n_u · f_ua ≤ N^max, ∀ a ∈ A^S
