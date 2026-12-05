A pet-food manufacturer blends candidate raw ingredients into a single can of cat food of a fixed target weight. Each candidate ingredient has a known cost per gram and contributes a specified mass fraction of each tracked nutritional component per gram of ingredient used.

The total grams of all ingredients blended into one can must equal the required can weight exactly. In addition, the total grams of each tracked nutrient in the finished can must satisfy any applicable minimum requirement (such as minimum protein and fat) and any applicable maximum allowance (such as maximum fibre and salt). Ingredient quantities are nonnegative continuous amounts.

Determine the grams of each ingredient per can that meet the exact can-weight target and all nutritional lower and upper bounds at minimum total ingredient cost per can.

Available input files:
- data/ingredients.csv — candidate ingredients with columns: ingredient, unit_cost.
- data/nutrients.csv — tracked nutrients and per-can bounds (blank if unbounded) with columns: nutrient, min_amount, max_amount.
- data/composition.csv — nutrient mass fraction per gram of ingredient with columns: ingredient, nutrient, content_per_gram.
- data/parameters.csv — scalar parameters with columns: parameter, value (contains can_weight).
