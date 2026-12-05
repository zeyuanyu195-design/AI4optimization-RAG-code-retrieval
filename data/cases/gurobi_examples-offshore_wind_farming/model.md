Sets
- V: network locations — turbines, transfer stations, coastal power stations (data/locations.csv: location)
- E ⊆ V × V: candidate directed cables (i, j) (data/cables.csv: from_location, to_location)

Parameters
- s_v: net power supply at location v in MW; > 0 turbine, 0 transfer station, < 0 power station (locations.csv: supply_mw)
- u_ij: capacity of cable (i, j) in MW (cables.csv: capacity_mw)
- c_ij: cost per MW flowing on cable (i, j) (cables.csv: flow_cost_per_mw)
- f_ij: fixed cost of installing cable (i, j) (cables.csv: fixed_install_cost)

Variables
- y_ij ∈ {0, 1}: 1 if cable (i, j) is installed, ∀ (i, j) ∈ E
- x_ij ≥ 0, continuous: power (MW) sent along cable (i, j), ∀ (i, j) ∈ E

Objective
- min Σ_{(i,j)∈E} c_ij · x_ij + Σ_{(i,j)∈E} f_ij · y_ij

Constraints
- Flow conservation: Σ_{j:(v,j)∈E} x_vj − Σ_{i:(i,v)∈E} x_iv = s_v, ∀ v ∈ V
- Capacity / install link: x_ij ≤ u_ij · y_ij, ∀ (i, j) ∈ E
