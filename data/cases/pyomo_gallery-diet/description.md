A daily meal plan must be selected from a menu of fast-food items to satisfy nutritional requirements at minimum total cost. Each menu item has a unit price per serving, a physical volume per serving, and known amounts of tracked nutrients per serving. Servings must be purchased in nonnegative integer quantities.

Every tracked nutrient has a required minimum daily intake, and some nutrients also impose a finite maximum daily intake; when the maximum intake entry is blank, no upper limit applies to that nutrient. In addition, the total volume of all consumed servings cannot exceed a specified maximum daily volume capacity.

Determine the integer number of servings of each food item to consume so that all minimum and maximum nutrient bounds and the total volume limit are satisfied at minimum total daily food cost.

Available input files (paths relative to working directory):
- data/foods.csv — one row per food item. Columns: food, cost (cost per serving), volume (volume per serving).
- data/nutrients.csv — one row per tracked nutrient. Columns: nutrient, min_intake (minimum required daily intake), max_intake (maximum allowed daily intake, or empty if unbounded above).
- data/food_nutrients.csv — nutrient content table. Columns: food, nutrient, amount (amount of nutrient per serving of food).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_volume (maximum total volume consumed).
