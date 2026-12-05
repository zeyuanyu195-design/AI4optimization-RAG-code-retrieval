Sets
- F: candidate food items (data/foods.csv: food)
- N: tracked nutrients (data/nutrients.csv: nutrient)

Parameters
- b_n: required minimum daily allowance of nutrient n (nutrients.csv: min_allowance)
- a_{f,n}: quantity of nutrient n provided per dollar spent on food f, equal to 0 for pairs omitted from the table (nutrition_values.csv: value_per_dollar)

Variables
- x_f ≥ 0, continuous: daily expenditure in dollars on food f, ∀ f ∈ F

Objective
- min Σ_{f∈F} x_f

Constraints
- Daily nutrient requirement: Σ_{f∈F} a_{f,n} · x_f ≥ b_n, ∀ n ∈ N
