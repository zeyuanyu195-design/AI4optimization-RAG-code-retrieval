Sets
- T: candidate truck spots (data/round1-day1_truck_node_data.csv: index)
- B: customer buildings (data/round1-day1_demand_node_data.csv: index)
- P = {(b, t) ∈ B × T : d̃_{b,t} > 0}: positive-demand building–truck-spot pairs (data/round1-day1_demand_truck_data.csv: demand_node_index, truck_node_index)

Parameters
- r: selling price per burrito (parameters.csv: burrito_price)
- k: ingredient cost per burrito (parameters.csv: ingredient_cost)
- f: daily fixed cost per placed truck (parameters.csv: truck_cost)
- d̃_{b,t}: distance-scaled burrito demand from building b at truck spot t, for (b, t) ∈ P (round1-day1_demand_truck_data.csv: scaled_demand)

Variables
- x_t ∈ {0, 1}: 1 if a truck is placed at spot t, ∀ t ∈ T
- y_{b,t} ∈ {0, 1}: 1 if customers at building b are served by a truck at spot t, ∀ (b, t) ∈ P

Objective
- max Σ_{(b,t)∈P} (r − k) · d̃_{b,t} · y_{b,t} − Σ_{t∈T} f · x_t

Constraints
- Open truck spot required to serve: y_{b,t} − x_t ≤ 0, ∀ (b, t) ∈ P
- At most one serving truck per building: Σ_{t:(b,t)∈P} y_{b,t} ≤ 1, ∀ b ∈ B
