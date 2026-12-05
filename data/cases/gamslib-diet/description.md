A nutrition planner wishes to construct a daily food budget for a moderately active adult by choosing how many dollars per day to spend on each available staple food item. Each dollar spent on a food item supplies known quantities of various essential nutrients (food–nutrient pairs absent from the nutrition table contribute zero of that nutrient).

For every tracked nutrient, the total daily nutrient intake summed across all purchased foods must be at least the required minimum daily allowance for that nutrient. Daily dollar expenditures on each food item are nonnegative continuous decisions.

Determine the daily expenditure (in dollars) on each food item that meets all minimum daily nutrient allowances at minimum total daily food cost.

Available input files (paths relative to working directory):
- data/foods.csv — candidate food items. Columns: food.
- data/nutrients.csv — tracked nutrients, measurement units, and required minimum daily allowances. Columns: nutrient, unit, min_allowance.
- data/nutrition_values.csv — nonzero nutritive content yielded per dollar spent on a food item. Columns: food, nutrient, value_per_dollar.
