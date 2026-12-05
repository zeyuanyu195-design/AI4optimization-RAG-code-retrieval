Sets
- F: food commodities (data/commodities.csv: commodity)
- N: tracked nutrients (data/nutrients.csv: nutrient)

Parameters
- b_n: minimum daily intake requirement for nutrient n ∈ N (data/nutrients.csv: min_daily)
- a_{f,n}: amount of nutrient n ∈ N supplied per dollar spent on commodity f ∈ F (data/nutrient_content.csv: amount_per_dollar)

Variables
- x_f ≥ 0, continuous: daily expenditure in dollars on food commodity f, ∀ f ∈ F

Objective
- min Σ_{f∈F} x_f

Constraints
- Daily nutrient requirement: Σ_{f∈F} a_{f,n} · x_f ≥ b_n, ∀ n ∈ N
