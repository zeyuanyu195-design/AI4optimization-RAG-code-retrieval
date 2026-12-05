A planner chooses crop areas, consumption, trade, fodder supply, straw transfers, supplements, and monthly labor across regions (each in a zone) and months to maximize consumer and producer surplus.

Market crops have slope `beta = p0 / (q0 · elas)` and intercept `alpha = p0 − beta · q0`, evaluated at `grid` spaced quantities `qs` from `(high · p0 − alpha) / beta` to `(low · p0 − alpha) / beta` with welfare `ws = alpha · qs + 0.5 · beta · qs^2` and unit-sum weights. Sales cannot exceed output (`reclass` maps yield to an aggregate crop, zeroing own yield; oilseeds also yield `oil · yield` of `veg-oil`). Net of `loss`, sales plus imports (≤ `ilim`, `pm`) equal exports (≤ `xlim`, `pe`) plus grid consumption.

When `yield > 0`, input cost is `tractor · ptrl + misc + pest + nfer · pnfl + pfer · ppfl − indprod · byprod_p`. Crop areas (≤ `ub` if `capped = 1`) obey monthly `area`, seasonal caps (`vmult` times `winter`/`summer`/`nili`), and `wcap`. Monthly labor divided by `day` uses family (≤ `fsh · farmers`, `wage · day`) and temporary labor (`tmult · wage · day`). Fodder (`feed > 0`) adjusts for straw transfers (`trans = 1`, `cost`); `green` times `grdf` ≤ `dry` fodder, and nutrients (`ps` times `prot`/`starch`) plus supplements (`prnut`) meet demands. Add `totmd`.

Available input files:
- data/regions.csv (region, zone, area, farmers, starch, protein, winter, summer, nili); data/region_month.csv (region, month, wage); data/transfers.csv (from_region, to_region, cost); data/parameters.csv (parameter, value).
- data/crops.csv (crop, capped, trans, fodder, season, reclass, oil, byprod_p, loss, prot, starch, misc, pest, nfer, pfer); data/demand.csv (crop, p0, pm, pe, q0, elas, ilim, xlim).
- data/crop_region.csv (crop, region, yield, indprod, ub); data/crop_zone.csv (crop, zone, tractor, feed); data/crop_zone_month.csv (crop, zone, month, land, labor, water).
