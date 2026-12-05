A canning company ships cases of canned goods from its canning plants to regional markets. Each plant can ship at most its capacity (in cases), and each market must receive at least its demand (in cases). Shipping cost is proportional to distance: every case shipped costs a fixed freight rate (in dollars per case per thousand miles) multiplied by the plant-to-market distance (in thousands of miles), and the total cost is reported in thousands of dollars. Shipment quantities may be fractional.

Decide how many cases to ship from each plant to each market so that all market demands are met without exceeding any plant capacity, at minimum total transportation cost (in thousands of dollars).

Available input files (paths relative to working directory):
- data/plants.csv — one row per canning plant. Columns: plant, capacity (cases).
- data/markets.csv — one row per market. Columns: market, demand (cases).
- data/distances.csv — one row per plant–market pair. Columns: plant, market, distance_thousand_miles.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains freight_per_case_per_thousand_miles.
