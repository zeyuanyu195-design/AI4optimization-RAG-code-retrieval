Sets
- F: farm fields (data/fields.csv: field)
- Y = (y_0, y_1, …, y_{|P|}): ordered years (data/years.csv: year), with base year y_0 (is_planning = 0) and planning years P = {y ∈ Y : is_planning = 1}, where pred(y) denotes the immediately preceding year in Y

Parameters
- a_f: acreage of field f (data/fields.csv: acres)
- c^0_f ∈ {0, 1}: base-year corn indicator for field f (data/fields.csv: initial_corn)
- L_y: minimum contracted corn acreage in planning year y ∈ P (data/years.csv: min_corn_acres)
- m_c, m_s, b_rot, U_dry: corn margin per acre, soybean margin per acre, rotation benefit per acre, and maximum annual corn dryer capacity in acres (data/parameters.csv: margin_corn, margin_soy, rotation_benefit, dryer_capacity)

Variables
- corn_{f,y} ∈ {0, 1}, binary: 1 if field f is planted with corn in year y (0 if soybeans), ∀ f ∈ F, y ∈ Y
- rotated_{f,y} ∈ {0, 1}, binary: 1 if field f switches crops between pred(y) and y, ∀ f ∈ F, y ∈ P

Objective
- max Σ_{f∈F} Σ_{y∈P} a_f · (m_s + (m_c − m_s) · corn_{f,y} + b_rot · rotated_{f,y})

Constraints
- Base-year crop state: corn_{f,y_0} = c^0_f, ∀ f ∈ F
- Ethanol contract floor: Σ_{f∈F} a_f · corn_{f,y} ≥ L_y, ∀ y ∈ P
- Grain dryer cap: Σ_{f∈F} a_f · corn_{f,y} ≤ U_dry, ∀ y ∈ P
- Exclusive-or crop rotation linearization (∀ f ∈ F, y ∈ P):
  - rotated_{f,y} − corn_{f,y} − corn_{f,pred(y)} ≤ 0
  - rotated_{f,y} − corn_{f,y} + corn_{f,pred(y)} ≥ 0
  - rotated_{f,y} + corn_{f,y} − corn_{f,pred(y)} ≥ 0
  - rotated_{f,y} + corn_{f,y} + corn_{f,pred(y)} ≤ 2
