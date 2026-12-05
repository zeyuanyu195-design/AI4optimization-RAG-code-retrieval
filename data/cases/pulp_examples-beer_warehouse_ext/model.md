Sets
- W: supply warehouses (data/warehouses.csv: warehouse)
- B: demand destinations including bars and dummy surplus node (data/bars.csv: bar)

Parameters
- s_w: supply capacity in crates at warehouse w ∈ W (data/warehouses.csv: supply)
- d_b: demand requirement in crates at destination b ∈ B (data/bars.csv: demand)
- c_{w,b}: per-crate transportation cost from warehouse w ∈ W to destination b ∈ B (data/shipping_costs.csv: unit_cost)

Variables
- x_{w,b} ≥ 0, integer: crates shipped from warehouse w to destination b, ∀ w ∈ W, b ∈ B

Objective
- min Σ_{w∈W} Σ_{b∈B} c_{w,b} · x_{w,b}

Constraints
- Warehouse supply limit: Σ_{b∈B} x_{w,b} ≤ s_w, ∀ w ∈ W
- Destination demand satisfaction: Σ_{w∈W} x_{w,b} ≥ d_b, ∀ b ∈ B
