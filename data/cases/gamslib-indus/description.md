A basin farm model plans fresh-upstream and saline-downstream canal polygons, maximizing income minus revenue-deviation risk and saline drainage/injection costs.

Responsive crops scale nitrogen, grain, and straw via diminishing returns; seasonal livestock TDN, green-fodder, and protein needs use fodder, straw, weeds, and concentrate, with bullocks capped by cattle. Linear expenditure demand depends on wedge-adjusted normal income and is met by output plus purchases, with mill cane capped by mill land. Canal/tubewell efficiencies, subirrigation, rain, seepage, evapotranspiration, and underflows from canal geometry, loss/Fireman-Gardner curves, weather, and heads enforce monthly land, draft, labor, tractor, water, and tubewell caps plus annual recharge.

Available input files (under data/):
- polygons.csv (poly, grp, param, val); crops.csv (crop, grp, pr, gm, gc, ee, bw, tk, tr, dk, dr); activities.csv (act, crop, y0, s0, c0, n0, p0, wk, wr)
- monthly.csv (act, month, land, bpr, lab, tr, wat); deviations.csv (crop, year, dev); animals.csv (animal, bm, cm, meat, tn, pr, lb); products.csv (product, pr, gm, ee, bw)
- months.csv (month, wage, bp, zw, zf, gw, gf); weather.csv (poly, month, ev, rn, rv, hc, cf, wp, wa); hydro.csv (tag, item, x, y); parameters.csv (parameter, value)
