A power system operator schedules thermal generators and wind power injection to serve a single-period system electricity demand forecast at minimum total operating cost, ignoring transmission limits.

Each thermal generator can either be committed (synchronized and on) or left uncommitted (off). If a thermal generator is committed, it incurs a fixed commitment cost, must generate between its minimum and maximum power output limits (in MW), and incurs an incremental generation cost per MWh of power output. If it is off, it incurs no fixed cost and its power output must be zero. Wind power can be injected continuously from zero up to the available wind power forecast (any unused wind power is spilled without penalty), incurring a given incremental cost per MWh injected. Total thermal generation plus wind power injection must exactly equal the system demand forecast.

Decide which thermal generators to commit, how much power each thermal generator dispatches, and how much wind power to inject so that demand is met exactly and total fixed commitment plus variable dispatch cost is minimized.

Available input files (paths relative to working directory):
- data/generators.csv — one row per thermal generator. Columns: generator, min_output (MW when committed), max_output (MW when committed), fixed_cost (cost when committed), variable_cost (cost per MWh generated).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains demand_forecast (MW), wind_forecast (MW), and wind_variable_cost (cost per MWh of wind power injected).
