A household plans weekly grocery purchases within a fixed monetary budget to maximize the number of distinct advanced recipes that can be prepared. Ingredients are sold in discrete fractional package sizes, where purchasing one package of a given size provides an amount equal to that size's amount scalar (in the ingredient's pricing unit) and costs that size's price scalar multiplied by the ingredient's base unit price. Whole-number counts of packages may be purchased for each package size and ingredient.

Each recipe specifies which ingredients it contains and the required quantity of each ingredient. A recipe qualifies as advanced only if its total count of matched ingredients is at least min_ingredients_per_recipe, enforced by requiring the product of the recipe selection indicator and its ingredient count to be at least min_ingredients_per_recipe times the selection indicator. At least min_recipes recipes must be prepared overall. For every ingredient, the total quantity purchased across all package sizes must cover the total quantity consumed by all selected recipes, with nonnegative leftover variables tracking unused quantities and a total expenditure variable tracking total grocery spend within the budget cap. Maximize the total number of selected recipes.

Available input files:
- data/ingredients.csv — catalog of purchasable ingredients with base unit prices and measurement units. Columns: ingredient, price, metric.
- data/recipes.csv — candidate recipes and their cuisine labels. Columns: recipe_id, cuisine.
- data/recipe_ingredients.csv — nonzero recipe–ingredient requirements and presence indicators. Columns: recipe_id, ingredient, quantity, contains.
- data/package_sizes.csv — purchasable package size tiers with price and unit-amount scalars. Columns: size_id, price_scalar, amount_scalar.
- data/parameters.csv — scalar parameters. Columns: parameter, value (contains budget, min_recipes, min_ingredients_per_recipe).
