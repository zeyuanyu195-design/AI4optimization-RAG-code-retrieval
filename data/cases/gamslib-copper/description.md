A world copper model plans mining/processing regions (stage m: mines, smelters, refineries) and market/fabrication regions (stage s: wire, tube/rod, sheet plants) in a target year.

Demands (cfr, cfs) compound from base demand over two intervals (y1, y2 years). Base scrap supplies (cil) compound over horizon H; missing base scrap types disable processes using them. Stage-m caps each scrap type; stage-s pools scrap. Ore mining is bounded by 1000 times reserves over H, and stage-s wire output is at least base wire capacity.

Stage-m trades ore/blister (cim) and ships refined copper (cfr) to stage-s plants or markets; stage-s ships semi-manufactures (cfs) to markets. Symmetrized sea distances drop their max single-node triangle excess, rail distances are symmetrized, freight sums fixed ocean (when sea > 0), sea, and rail rates, and tariffs (% of reference prices) apply to cross-region semi-manufactures and non-duty-free refined copper. Unit use is at most base capacity plus binary-triggered expansion (capped at max_mult times scale) with an unused-scale slack annualized by capital recovery factor; operating costs scale by utilization plus scrap cost. Minimize annual capital, operating, freight, and tariff costs (million dollars).

Available input files:
- data/commodities.csv (commodity, in_m, in_s, role, t_fix, t_sea, t_rail); data/processes.csv (process, stage, ore_mine, unit, util, scrap_price, min_cap); data/io_matrix.csv (commodity, process, coeff).
- data/locations.csv (stage, location, g1, g2, scrap_g, t_ref, t_semi); data/units.csv (stage, location, unit, cap0, op0, fix, var, scale); data/reserves.csv (location, process, reserves).
- data/region_commodities.csv (stage, location, commodity, scrap0, demand0); data/distances.csv (u, v, sea, rail, no_tariff); data/parameters.csv (parameter, value).
