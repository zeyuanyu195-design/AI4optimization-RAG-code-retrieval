A forestry authority seeks an optimal steady-state plantation and wood-processing plan. Each tree species has a known total forest land endowment (thousand ha), split across site quality classes by fixed shares. Rotation age classes are ordered, where the k-th class (1-indexed) has rotation age k times age_step_years.

In steady state, managing an annual harvest-and-replant area (thousand ha/year) of a species, site class, and age class occupies standing forest land equal to rotation age times annual area; for every species and site class, total standing area across age classes cannot exceed species land times site share. Harvesting one hectare yields given log volumes (m3/ha) by log type (role = log), defining annual log supplies (thousand m3/year).

Industrial processes operate at nonnegative input throughputs (thousand m3/year), consuming logs or intermediate residuals (negative coefficients) and yielding residuals or final products (positive coefficients). For each commodity, net process output plus log supply (for log types) must cover final shipments (thousand units/year, for role = final). Each mill's required annual capacity equals its usage-weighted sum of process throughputs.

Maximize net annual steady-state benefit (thousand US$/year): final-product sales revenue minus annualized mill capital cost (capital recovery factor rho / (1 − (1 + rho)^(−plant_life_years)) times mill unit investment cost, at discount_rate rho), process operating cost, log cutting cost (cutting_cost_per_m3 times total log supply), and compounded planting cost (planting_cost_per_ha times (1 + rho)^(rotation age), reflecting outlays one rotation before harvest).

Available input files:
- data/commodities.csv (commodity, role, sales_price); data/species.csv (species, land_1000ha); data/site_classes.csv (site_class, share); data/age_classes.csv (age_class).
- data/managed_forest_yield.csv (age_class, site_class, species, log_type, yield_m3_per_ha).
- data/processes.csv (process, cost_per_m3_input); data/process_io.csv (commodity, process, coefficient).
- data/mills.csv (mill, investment_cost_per_m3); data/mill_usage.csv (mill, process, usage).
- data/parameters.csv (parameter, value: planting_cost_per_ha, cutting_cost_per_m3, plant_life_years, age_step_years, discount_rate).
