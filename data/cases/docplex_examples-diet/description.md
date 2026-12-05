A diet planner selects integer numbers of servings from a catalog of candidate foods to satisfy daily nutritional intake bounds at minimum total cost.

Each candidate food has a unit cost per serving and lower and upper bounds on the integer number of servings that may be purchased per day. Each tracked nutrient has a required minimum daily intake and an allowable maximum daily intake, and each serving of a food supplies a known amount of every nutrient.

Choose an integer serving quantity for every food within its individual serving bounds so that total daily intake of every nutrient lies between that nutrient's minimum and maximum bounds, while minimizing total daily expenditure across all selected foods.

Available input files:
- data/foods.csv — food catalog, unit prices, and serving bounds. Columns: food, unit_cost, qmin, qmax.
- data/nutrients.csv — daily lower and upper intake limits per nutrient. Columns: nutrient, qmin, qmax.
- data/food_nutrients.csv — nutrient content per serving of each food. Columns: food, nutrient, amount.
