A cannery company ships cases of canned goods from its production plants to regional markets. Each production plant has a maximum supply capacity (in cases) that its total outgoing shipments cannot exceed, and each regional market has a required demand (in cases) that must be satisfied by incoming shipments. Every plant–market route has a given unit shipping cost per case (proportional to route distance), and shipment quantities may be fractional.

Determine the nonnegative shipment quantity from each production plant to each regional market so that no plant exceeds its supply capacity, every market receives at least its demand, and total shipping cost across all routes is minimized.

Available input files (paths relative to working directory):
- data/plants.csv — one row per production plant. Columns: plant, capacity (cases).
- data/markets.csv — one row per destination market. Columns: market, demand (cases).
- data/distances.csv — one row per plant–market pair. Columns: plant, market, shipping_cost (cost per case shipped).
