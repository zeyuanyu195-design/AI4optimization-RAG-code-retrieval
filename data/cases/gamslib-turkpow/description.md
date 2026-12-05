A national power utility plans the least-cost expansion of its generating system over a set of milestone years after a base year. Capacity added in a milestone year (its "vintage") is available from that year on.

Demand follows a load-duration curve with blocks ranked from peak to low. Each block has a base-year demand level (MW) and hours per year; a milestone year's demand is the base level grown at a constant annual rate over the years since the base year, rounded to the nearest MW. Output is scheduled as incremental block loads: a block's duration fraction is the cumulative hours of that block and all higher-load blocks divided by the hours of a year, and for every block the output assigned to it and all lower-load blocks must cover its demand level.

Hydro projects have an initial capacity, availability, an energy factor limiting duration-weighted output relative to installed capacity, operating and capital costs, a life and a maximum total new capacity. Thermal technologies have an initial capacity (belonging to the first milestone vintage), availability, operating and capital costs that change at annual rates according to the vintage year, a life and a maximum total new capacity ("inf" = unlimited). Additions are allowed only for the (plant, year) pairs in the expansion-bound files, within the given minimum and maximum ("inf" = no upper bound).

In every milestone year:
- a hydro project's total block output is at most availability times installed capacity (initial plus additions so far), and its duration-weighted output at most energy factor times installed capacity;
- a thermal vintage's total block output is at most availability times that vintage's capacity;
- availability-weighted installed capacity of all plants must cover peak demand plus the reserve margin;
- total installed hydro capacity may not exceed a given share of peak demand.

A year's cost is the capital charge on all capacity added so far (capital cost times capital recovery factor ρ/(1−(1+ρ)^(−life))) plus operating cost times duration-weighted output. Costs are discounted by (1+ρ)^(−years since base year), ρ being the interest rate. Minimize total discounted cost.

Available input files (paths relative to working directory):
- data/load_blocks.csv — Columns: block, rank (1 = peak), hours_per_year, base_year_demand_mw.
- data/periods.csv — milestone years in order. Columns: year.
- data/hydro_plants.csv — Columns: plant, init_cap_mw, avail, energy_factor, op_cost (per MW-year), cap_cost (per MW), life_years, max_new_mw.
- data/thermal_plants.csv — Columns: plant, init_cap_mw, avail, op_cost, op_cost_growth, cap_cost, cap_cost_growth (annual rates), life_years, max_new_mw.
- data/hydro_expansion_bounds.csv, data/thermal_expansion_bounds.csv — Columns: plant, year, min_addition_mw, max_addition_mw.
- data/parameters.csv — Columns: parameter, value: base_year, interest_rate, peak_reserve_margin, max_hydro_share_of_peak, annual_demand_growth.
