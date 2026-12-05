Sets
- I: thermal generators (data/generators.csv: generator)

Parameters
- g^{min}_i, g^{max}_i: minimum and maximum power output in MW of thermal generator i when committed (data/generators.csv: min_output, max_output)
- c^f_i: fixed commitment cost of thermal generator i (data/generators.csv: fixed_cost)
- c^g_i: variable generation cost in \$/MWh of thermal generator i (data/generators.csv: variable_cost)
- d^f: system electricity demand forecast in MW (data/parameters.csv: demand_forecast)
- w^f: available wind power forecast in MW (data/parameters.csv: wind_forecast)
- c^w: variable cost in \$/MWh of wind power injection (data/parameters.csv: wind_variable_cost)

Variables
- 0 ≤ g_i ≤ g^{max}_i, continuous: power output in MW of thermal generator i, ∀ i ∈ I
- 0 ≤ w ≤ w^f, continuous: wind power injection in MW
- u_i ∈ {0,1}: 1 if thermal generator i is committed (on), 0 otherwise, ∀ i ∈ I

Objective
- min Σ_{i∈I} (c^g_i · g_i + c^f_i · u_i) + c^w · w

Constraints
- Power balance: Σ_{i∈I} g_i + w = d^f
- Maximum output when committed: g_i ≤ g^{max}_i · u_i, ∀ i ∈ I
- Minimum output when committed: g_i ≥ g^{min}_i · u_i, ∀ i ∈ I
