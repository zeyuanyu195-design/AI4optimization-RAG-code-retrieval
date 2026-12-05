A forestry authority plans converting existing forests into managed plantations and expanding mills over a planning horizon within a longer extended horizon of equal-length periods.

Each species' land is split across site classes by fixed shares and across initial age classes: an initial class's proportion is its weight divided by that species' weight sum and by 100, times site share and species land (thousand ha). Cutting an existing stand in planning period q (0-indexed) gives the existing-forest yield shifted by q age classes (zero out of range), allowed when positive. Cumulative cut (period length times annual cuts) cannot exceed initial area, and stands with harvest age at most the protected cut age cannot be cut.

Stands planted in a planning period may be cut in a later planning period (managed yield at the lag age class) or a post-horizon period three periods later (third age class) when yield is positive. Annual planting per species, site class, and planning period cannot exceed annual area cleared from existing plus harvested managed stands.

Annual log supply per log type equals total harvest in each extended period and is nondecreasing across extended periods. In each planning period, processes convert logs and residuals into residuals and final goods via input-output coefficients within mill capacities; mill additions last for mill life over period length (rounded) periods with annualized capital charges via the capital recovery factor. Maximize discounted annual net benefit over the planning horizon (sales minus capital, process, cutting, and planting costs, discounted from period one).

Available input files:
- data/species.csv (species, land_1000ha); data/site_classes.csv (site_class, share); data/age_classes.csv (age_class, age_years); data/initial_age_distribution.csv (age_class, species, percent).
- data/existing_forest_yield.csv (age_class, species, log_type, yield_m3_per_ha); data/managed_forest_yield.csv (age_class, site_class, species, log_type, yield_m3_per_ha).
- data/periods.csv (period, in_planning_horizon); data/commodities.csv (commodity, role, sales_price).
- data/processes.csv (process, cost_per_m3_input); data/process_io.csv (commodity, process, coefficient).
- data/mills.csv (mill, investment_cost_per_m3); data/mill_usage.csv (mill, process, usage).
- data/parameters.csv (parameter, value: planting_cost_per_ha, cutting_cost_per_m3, mill_life_years, discount_rate, period_length_years, max_protected_cut_age_years).
