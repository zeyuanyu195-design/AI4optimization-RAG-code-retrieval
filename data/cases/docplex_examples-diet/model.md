Sets
- F: candidate foods (data/foods.csv: food)
- N: tracked nutrients (data/nutrients.csv: nutrient)

Parameters
- c_f: cost per serving of food f (foods.csv: unit_cost)
- l^F_f, u^F_f: minimum and maximum daily servings of food f (foods.csv: qmin, qmax)
- l^N_n, u^N_n: minimum and maximum daily intake of nutrient n (nutrients.csv: qmin, qmax)
- a_{f,n}: amount of nutrient n in one serving of food f (food_nutrients.csv: amount)

Variables
- l^F_f ≤ q_f ≤ u^F_f, integer: daily servings of food f purchased, ∀ f ∈ F

Objective
- min Σ_{f∈F} c_f · q_f

Constraints
- Nutrient lower bound: Σ_{f∈F} a_{f,n} · q_f ≥ l^N_n, ∀ n ∈ N
- Nutrient upper bound: Σ_{f∈F} a_{f,n} · q_f ≤ u^N_n, ∀ n ∈ N
