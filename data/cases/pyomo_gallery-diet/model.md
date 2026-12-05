Sets
- F: candidate food items (data/foods.csv: food)
- N: tracked nutrients (data/nutrients.csv: nutrient), with subset N_U = {j ∈ N : Nmax_j is finite} having an explicit upper intake bound

Parameters
- c_i: cost per serving of food i (data/foods.csv: cost)
- V_i: volume per serving of food i (data/foods.csv: volume)
- a_ij: amount of nutrient j in one serving of food i (data/food_nutrients.csv: amount)
- Nmin_j: minimum daily intake of nutrient j (data/nutrients.csv: min_intake)
- Nmax_j: maximum daily intake of nutrient j for j ∈ N_U (data/nutrients.csv: max_intake)
- Vmax: maximum total daily volume of food consumed (data/parameters.csv: max_volume)

Variables
- x_i ∈ ℤ_{≥0}, integer: number of servings of food i consumed, ∀ i ∈ F

Objective
- min Σ_{i∈F} c_i · x_i

Constraints
- Minimum nutrient intake: Σ_{i∈F} a_ij · x_i ≥ Nmin_j, ∀ j ∈ N
- Maximum nutrient intake: Σ_{i∈F} a_ij · x_i ≤ Nmax_j, ∀ j ∈ N_U
- Total volume limit: Σ_{i∈F} V_i · x_i ≤ Vmax
