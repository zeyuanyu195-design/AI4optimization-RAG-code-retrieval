Sets
- O: crude oil types (data/crude_oils.csv: oil)
- G: finished fuel grades (data/gasolines.csv: gasoline)

Parameters
- c_o: daily purchase capacity of crude oil o in barrels (data/crude_oils.csv: capacity)
- p^oil_o: purchase price per barrel of crude oil o (data/crude_oils.csv: price)
- q^oct_o: octane rating of crude oil o (data/crude_oils.csv: octane)
- q^lead_o: lead rating of crude oil o (data/crude_oils.csv: lead)
- d_g: baseline daily demand of fuel grade g in barrels (data/gasolines.csv: demand)
- p^gas_g: selling price per barrel of fuel grade g (data/gasolines.csv: price)
- m^oct_g: minimum octane rating required for fuel grade g (data/gasolines.csv: octane)
- m^lead_g: maximum lead rating allowed for fuel grade g (data/gasolines.csv: lead)
- c_prod: refining cost per barrel blended (data/parameters.csv: production_cost)
- P_max: maximum total daily barrels processed (data/parameters.csv: production_max)
- α: demand increase in barrels per unit of advertising spend (data/parameters.csv: advert_return)

Variables
- x_{o,g} ≥ 0, continuous: barrels of crude oil o blended into fuel grade g per day, ∀ o ∈ O, g ∈ G
- a_g ≥ 0, continuous: daily advertising expenditure for fuel grade g, ∀ g ∈ G

Objective
- max Σ_{o∈O} Σ_{g∈G} (p^gas_g − p^oil_o − c_prod) · x_{o,g} − Σ_{g∈G} a_g

Constraints
- Demand fulfillment: Σ_{o∈O} x_{o,g} − α · a_g = d_g, ∀ g ∈ G
- Crude oil supply limit: Σ_{g∈G} x_{o,g} ≤ c_o, ∀ o ∈ O
- Minimum octane specification: Σ_{o∈O} (q^oct_o − m^oct_g) · x_{o,g} ≥ 0, ∀ g ∈ G
- Maximum lead specification: Σ_{o∈O} (q^lead_o − m^lead_g) · x_{o,g} ≤ 0, ∀ g ∈ G
- Refinery processing capacity: Σ_{o∈O} Σ_{g∈G} x_{o,g} ≤ P_max
