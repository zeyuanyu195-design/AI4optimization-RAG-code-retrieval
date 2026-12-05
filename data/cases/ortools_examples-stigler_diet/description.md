A nutrition planner constructs a minimum-cost daily diet from a catalog of food commodities so that daily nutritional intake meets or exceeds minimum daily allowances across a set of essential nutrients. Each commodity has a recorded retail unit and reference retail price (in cents) for context, while its nutritional composition table directly reports the amount of each nutrient supplied per one dollar of expenditure on that commodity.

Choose nonnegative daily dollar expenditures across the food commodities so that the total daily intake of every nutrient is at least its prescribed minimum daily requirement, while minimizing total daily diet expenditure in dollars.

Available input files:
- data/commodities.csv — one row per food commodity with reference unit and price metadata. Columns: commodity, unit, price_1939_cents.
- data/nutrients.csv — one row per tracked nutrient with its minimum daily requirement. Columns: nutrient, min_daily.
- data/nutrient_content.csv — nutrient yield per one dollar of expenditure on each commodity. Columns: commodity, nutrient, amount_per_dollar.
