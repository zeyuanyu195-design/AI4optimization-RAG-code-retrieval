Plan multi-period cement production, shipments, trade, and capacity expansion across plants and markets. Plants run processes (dry/wet clinker, grinding) with input-output coefficients over local inputs, imported clinker/fuel, and cement. Units split into scale-economy kilns (at most one discrete kiln size per plant and expansion period, power-law capital cost * site factor, plus plant kiln cap) and proportional mills (continuous additions). Committed expansions equal 1.

Period demand grows exponentially from base demand and splits across markets by fixed shares, met by plant shipments + port imports. Road unit costs equal terminal charge + rate * distance * terrain factor (fuel scaled vs. clinker). Period caps bound cement exports/imports and clinker imports. Annualized capital uses a capital-recovery factor; recurrent cost sums local-input process costs and fixed unit capacity costs; working capital applies to recurrent + import costs; net period cost (capital + recurrent + transport + import + working capital - export credit) is discounted from period midyear to discount base year. Minimize total discounted net cost.

Available input files (all under data/):
- plants.csv (plant, site_factor, kiln_capacity_limit), markets.csv (market, demand_share_pct)
- productive_units.csv (unit, reference_cost, reference_size, scale_exponent, fixed_cost), kiln_sizes.csv (size, capacity)
- capacity_use.csv (unit, process, coefficient), initial_capacity.csv (unit, plant, capacity)
- io_coefficients.csv (commodity, process, coefficient), commodities.csv (commodity, role, domestic_price)
- periods.csv (period, expansion_allowed), committed_expansions.csv (unit, plant, size, period)
- road_links.csv (origin, destination, distance_km, cost_factor), parameters.csv (parameter, value)
