An operator schedules the hourly multi-carrier energy dispatch of an integrated energy hub across a sequence of operating hours to satisfy time-varying electrical, heating, and cooling loads at minimum total energy purchase cost. In each hour, the hub purchases electrical energy from the power grid at that hour's electricity tariff and natural gas from the gas network at a constant unit gas price.

Imported grid electricity passes through an electrical transformer with a fixed electricity-to-electricity conversion efficiency to supply the hourly electrical demand exactly. Imported natural gas fuels a gas furnace with a fixed gas-to-heat conversion efficiency, producing thermal output that splits into two nonnegative streams: direct heating flow delivered to meet the hourly heating demand exactly, and thermal input fed into an absorption chiller. The thermal input routed to the absorption chiller cannot exceed the chiller's maximum thermal input capacity, and the chiller converts that thermal input at a fixed heat-to-cooling efficiency to satisfy the hourly cooling demand exactly.

Determine the nonnegative hourly grid electricity import, natural gas consumption, direct heating thermal flow, and chiller thermal input that satisfy all hourly conversion and load balances at minimum total electricity and gas procurement cost.

Available input files (paths relative to working directory):
- data/hourly_data.csv — hourly demands and electricity tariffs. Columns: hour, Dh (heating demand), De (electrical demand), Dc (cooling demand), lamda (electricity price).
- data/parameters.csv — scalar equipment capacities, conversion efficiencies, and fuel price. Columns: parameter, value. Contains CBmax, eta_ee, eta_ghf, eta_hc, gas_price.
