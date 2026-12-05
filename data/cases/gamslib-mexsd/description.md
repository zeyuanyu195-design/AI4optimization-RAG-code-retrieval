A dynamic Mexican steel and mining model plans extraction, steelmaking, rail shipments, trade, and capacity expansion over periods T (theta years each; TE has expand=1).

Mines extract coke and pellets (cm) across n_levels tiers, each with cumulative stock rlev * wmax / (n_levels * theta) and prices rising from p_low to p_high via exponent expo. Plants buy domestic inputs (cr: energy=1 gets subsidy; ramp_cap > 0 ramps linearly from p_dom to ramp_cap across T), import raw inputs (cm) or steel (cf) at p_imp plus port rail cost, ship sponge iron (ci) between plants, and export steel (cf) up to eu per period at p_exp minus port rail cost.

Market demands compound annually at gd% over theta * ord(t) years from dt * (1 + rse/100) * share. Per plant and period, ironmaking (is_iron=1) is at most iron, and unit use is at most cap0 plus cumulative capacity added on expandable units (expand=1) over TE up to t. Expandable units pick four segment weights summing to binary y at knots (0, phihat*(0.5^(beta-1)-1)), (hhat, phihat), (s3*hhat, s3*phihat), (s4*hhat, s4*pen4*phihat), scaled by site and capital recovery factor. Rail cost is rail_fix + rail_var * km if km > 0 (interplant km symmetrized). Minimize discounted capital, input, freight, and import costs minus export revenue (million dollars).

Available input files:
- data/periods.csv (period, expand); data/locations.csv (kind, location, site, subsidy, share, port_km); data/mines.csv (mine, commodity, p_low, p_high, wmax, expo).
- data/commodities.csv (commodity, role, energy, p_dom, ramp_cap, p_imp, p_exp); data/units.csv (unit, expand, hhat, phihat, beta); data/processes.csv (process, unit, util, is_iron).
- data/io_matrix.csv (commodity, process, coeff); data/capacities.csv (unit, plant, cap0); data/rail_distances.csv (kind, u, v, km); data/parameters.csv (parameter, value).
