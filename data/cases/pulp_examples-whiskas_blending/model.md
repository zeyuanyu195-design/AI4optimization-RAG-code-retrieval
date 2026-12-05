Sets
- I: candidate raw ingredients (data/ingredients.csv: ingredient)
- N: tracked nutrients (data/nutrients.csv: nutrient), with subsets N^{min} (nutrients with non-empty min_amount) and N^{max} (nutrients with non-empty max_amount)

Parameters
- c_i: cost per gram of ingredient i ∈ I (data/ingredients.csv: unit_cost)
- a_{i,n}: grams of nutrient n ∈ N per gram of ingredient i ∈ I (data/composition.csv: content_per_gram)
- L_n: minimum required grams of nutrient n ∈ N^{min} per can (data/nutrients.csv: min_amount)
- U_n: maximum allowed grams of nutrient n ∈ N^{max} per can (data/nutrients.csv: max_amount)
- W: target total weight in grams per can (data/parameters.csv: can_weight)

Variables
- x_i ≥ 0, continuous: grams of ingredient i included per can, ∀ i ∈ I

Objective
- min Σ_{i∈I} c_i · x_i

Constraints
- Total can weight: Σ_{i∈I} x_i = W
- Minimum nutrient requirement: Σ_{i∈I} a_{i,n} · x_i ≥ L_n, ∀ n ∈ N^{min}
- Maximum nutrient allowance: Σ_{i∈I} a_{i,n} · x_i ≤ U_n, ∀ n ∈ N^{max}
