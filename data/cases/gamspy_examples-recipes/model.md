Sets
- I: purchasable ingredients (data/ingredients.csv: ingredient)
- R: candidate recipes (data/recipes.csv: recipe_id)
- S: purchasable package size tiers (data/package_sizes.csv: size_id)

Parameters
- p_i: base price per unit of ingredient i (data/ingredients.csv: price)
- PPS_s: price scalar of package size s (data/package_sizes.csv: price_scalar)
- APS_s: unit-amount scalar of package size s (data/package_sizes.csv: amount_scalar)
- C_{s,i} = PPS_s · p_i: cost per package of size s of ingredient i, ∀ s ∈ S, i ∈ I
- A_{r,i}: quantity of ingredient i used in recipe r, 0 if absent (data/recipe_ingredients.csv: quantity)
- K_{r,i} ∈ {0, 1}: 1 if recipe r contains ingredient i, 0 otherwise (data/recipe_ingredients.csv: contains)
- B: maximum grocery expenditure budget (data/parameters.csv: budget)
- N_rec: minimum total number of recipes to prepare (data/parameters.csv: min_recipes)
- N_ing: minimum ingredient count required for a selected recipe (data/parameters.csv: min_ingredients_per_recipe)

Variables
- z_{s,i} ≥ 0, integer: number of packages of size s of ingredient i purchased, ∀ s ∈ S, i ∈ I
- x_r ∈ {0, 1}, binary: 1 if recipe r is selected to prepare, ∀ r ∈ R
- l_i ≥ 0, continuous: leftover unused quantity of ingredient i, ∀ i ∈ I
- m ∈ (-∞, ∞), continuous: total money spent on purchased ingredients

Objective
- max Σ_{r∈R} x_r

Constraints
- Budget cap: Σ_{s∈S} Σ_{i∈I} C_{s,i} · z_{s,i} ≤ B
- Ingredient sufficiency: Σ_{r∈R} A_{r,i} · x_r - Σ_{s∈S} APS_s · z_{s,i} ≤ 0, ∀ i ∈ I
- Leftover balance: l_i - Σ_{s∈S} APS_s · z_{s,i} + Σ_{r∈R} A_{r,i} · x_r = 0, ∀ i ∈ I
- Minimum recipes: Σ_{r∈R} x_r ≥ N_rec
- Advanced recipe eligibility: (Σ_{i∈I} K_{r,i} - N_ing) · x_r ≥ 0, ∀ r ∈ R (omitting zero-coefficient rows where Σ_{i∈I} K_{r,i} = N_ing)
- Expenditure accounting: m - Σ_{s∈S} Σ_{i∈I} C_{s,i} · z_{s,i} = 0
