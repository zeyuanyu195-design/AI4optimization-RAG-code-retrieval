A national macroeconomic planner coordinates production, inventory stocks, and permanent capacity expansion across interdependent industrial sectors over an ordered sequence of active planning years followed by a post-horizon steady-state year (all quantities measured in millions of dollars).

Because of production and construction lags, industrial inputs committed in year t yield finished output available in year t + 1, and investment inputs committed in year t create permanent additional annual productive capacity becoming effective at the beginning of year t + 2. Consequently, no newly produced output becomes available in the first active year, and no newly constructed capacity can take effect in the first two active years or in the post-horizon year (those quantities are fixed to zero).

Each industry starts at the beginning of the first active year with a given initial stock and initial annual productive capacity, and must satisfy a constant annual exogenous consumption demand in every active year:
- In the first active year, each industry's initial stock must cover exogenous demand, production inputs required for the second active year's output across all industries, capacity-expansion inputs required for the third active year's new capacity across all industries, and ending first-year stock.
- In each intermediate active year (all active years except the first and last), available output in year t plus prior-year ending stock must cover exogenous demand, production inputs for year t + 1 output, capacity-expansion inputs for year t + 2 new capacity, and ending year t stock.
- In the final active year, available output plus prior-year ending stock must cover exogenous demand, production inputs for post-horizon output, and ending stock (no capacity additions occur beyond the active horizon).
- Beyond the active horizon, the economy enters a static Leontief steady state in which steady-state output x_i of each industry satisfies x_i − Σ_j prod_coeff_{i,j} · x_j = annual_demand_i; post-horizon output in each industry must be at least x_i.
- In every active year, each industry's output cannot exceed its initial productive capacity plus cumulative capacity additions effective up to and including that year.

Each unit of output becoming available in an active year and each unit of extra capacity becoming effective in an active year require fixed industry-specific labor inputs. Find a feasible dynamic plan that maximizes total labor employment across all industries over the active planning years.

Available input files (paths relative to working directory):
- data/industries.csv — one row per industry. Columns: industry, initial_stock, initial_capacity, annual_demand, labor_prod (labor per unit of output), labor_extra_cap (labor per unit of added capacity).
- data/io_coefficients.csv — one row per (input_industry, output_industry) pair. Columns: input_industry, output_industry, prod_coeff (input in year t per unit of output in year t+1), cap_coeff (input in year t per unit of extra capacity effective in year t+2).
- data/years.csv — ordered model years. Columns: year, is_active (1 for active planning years, 0 for the post-horizon steady-state year).
