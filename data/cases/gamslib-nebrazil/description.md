A regional farm model plans crops, livestock, soil downgrading, sharecropping, consumption, labor, demand, and exports on selected zones (sel = 1), maximizing consumer-producer surplus minus risk.

Farms hold active soils (good, medium, pasture) with cascading downgrading. Long-cycle crops commit fixed shares, capping long-cycle activities (crops with positive share), reducing annual cropland, and crediting fourth-year pasture. Sharecropping farms (sh = 1) allot sps-ha plots to sharecroppers keeping 1 - spr of output, supplying sfs workers, and selling via proprietors (retaining mktmarg); both pick bundle mixes valued at vsc. Monthly crop and livestock labor uses bounded family, temporary, and permanent labor (wage pwf * pw0) within supply rls; sales split between exports and Frisch-segmented demand (nG steps between pmx and pmn), penalizing state-weighted revenue deviations where phi > 0.

Available input files (under data/):
- zones.csv (zone, sel, plv, rls, tw, pw0, vsc, sps); crops.csv (crop, grp, ex, eg, spr); farms.csv (zone, farm, fn0, fs, sh, phi)
- yields.csv (crop, act, land, zone, y0); demand.csv (crop, zone, qd, p0); livestock.csv (zone, rec, med, pas, rat); tables.csv (kind, a, b, c, val); parameters.csv (parameter, value)
