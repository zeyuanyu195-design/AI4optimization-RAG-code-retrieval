Sets
- N_S: supplier cities parsed from Name ending `" S"` by stripping `" S"` (data/node_types.csv: Name)
- N_{TS}: transit-hub cities parsed from Name ending `"TS"` by stripping `" TS"` (node_types.csv: Name)
- N_B: beneficiary cities parsed from Name ending `"D"` by stripping `" D"` (node_types.csv: Name)
- N = N_S ∪ N_{TS} ∪ N_B: all cities; E ⊆ N × N: distinct directed city pairs (A, B) in edge_costs.csv, with δ⁻(i) = {j : (j, i) ∈ E} and δ⁺(i) = {j : (i, j) ∈ E}
- F: food types (data/food_nutrition.csv: Food); U: nutrients (data/nutrient_requirements.csv: all columns except Type)

Parameters
- b_j: number of beneficiaries in city j ∈ N_B (node_types.csv: Demand on row Name = j ∥ " D")
- t_{i,j}: unit transport cost on directed link (i, j) ∈ E, taking the last row's tCost for each (A, B) pair (edge_costs.csv: tCost)
- m_u: minimum daily per-person requirement of nutrient u ∈ U (nutrient_requirements.csv)
- κ: upper-bound multiplier on nutrient intake (parameters.csv: max_nutrient_multiplier); M_u = κ · m_u
- v_{f,u}: amount of nutrient u in one unit of food f (food_nutrition.csv)
- p_{i,f}: unit procurement cost of food f at supplier i ∈ N_S, equal to Mean in food_costs.csv if (i, f) is listed and InternationalPrice in food_internationalprice.csv otherwise
- P̄: upper bound on food procured per (f, i) pair (parameters.csv: max_procurement)

Variables
- r_{f,j} ≥ 0, continuous: per-person ration of food f in beneficiary city j, ∀ f ∈ F, j ∈ N_B
- 0 ≤ s_{f,i} ≤ P̄, continuous: quantity of food f procured at supplier city i, ∀ f ∈ F, i ∈ N_S
- x_{f,i,j} ≥ 0, continuous: quantity of food f shipped along directed link (i, j), ∀ f ∈ F, (i, j) ∈ E

Objective
- min Σ_{f∈F} Σ_{i∈N_S} p_{i,f} · s_{f,i} + Σ_{f∈F} Σ_{(i,j)∈E} t_{i,j} · x_{f,i,j}

Constraints
- Minimum nutrition: Σ_{f∈F} v_{f,u} · r_{f,j} ≥ m_u, ∀ u ∈ U, j ∈ N_B
- Maximum nutrition: Σ_{f∈F} v_{f,u} · r_{f,j} ≤ M_u, ∀ u ∈ U, j ∈ N_B
- Flow balance (beneficiary only): Σ_{j∈δ⁻(i)} x_{f,j,i} − Σ_{j∈δ⁺(i)} x_{f,i,j} − b_i · r_{f,i} = 0, ∀ f ∈ F, i ∈ N_B ∖ N_S
- Flow balance (supplier only): Σ_{j∈δ⁻(i)} x_{f,j,i} − Σ_{j∈δ⁺(i)} x_{f,i,j} + s_{f,i} = 0, ∀ f ∈ F, i ∈ N_S ∖ N_B
- Flow balance (both): Σ_{j∈δ⁻(i)} x_{f,j,i} − Σ_{j∈δ⁺(i)} x_{f,i,j} − b_i · r_{f,i} + s_{f,i} = 0, ∀ f ∈ F, i ∈ N_B ∩ N_S
