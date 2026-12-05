A brigade plans paddy triple-cropping, upland crops, pigs, feed mixing, composting, purchases, and quota/above-quota sales to maximize net cash income (yuan). Commodity group flags are C (crops), G (grains), U (upland), P (purchased), S (sold), and F (fertilizers).

Paddy land uses sequences at normal intensity, plus high where allowed, planting crops by area shares at share-weighted crop costs. Base paddy yield (tons/mu) is jin yield over 1000 times jin-per-kg, scaled by the high-yield multiplier at high intensity; sequence output is yield times share. Straw sums straw ratios times output except plowed-under early rice; rapeseed-cake is cake ratio times rapeseed output; seed balance requires (1 − seed ratio) times gm-seeds area − seed ratio times g-manure area ≥ 0. Upland grows U crops at upland yields.

Period daily paddy labor (gongs/days, share-weighted) ≤ (1 + adj) times labor supply. Pig activities use pig_io at unit costs; feed mixing turns 1 ton of grain into g-feed; fertilization (at fertilizer cost/ton) uses recipe tons, or 1 ton of itself if unreciped.

Effective fertilizer content (% weight) sums utilization times nutrient percent / 100. Crop N, P2O5, K2O offtakes (tons/mu) are percents times base yield / 100; normal demands are N offtake times inr (immediate N), N offtake (total N), P2O5 offtake times (1 − soil P2O5), K2O offtake times (1 − soil K2O) minus irrigation water times water K2O ppm over 10^6 times mu-per-ha, and hdr times (total − immediate N), times nutrient multipliers at high intensity. Sequence demand subtracts early-rice straw ratio times output times (c-straw content / 100) times share. Paddy plus upland (0.001 times kg/mu) demand ≤ supply (0.01 times content).

Purchases pay unit prices (up to positive limits), with amm-bi bounded by paddy (0.001 times kg/mu times share) and sales allocations. Sold goods earn procurement prices on quota sales (meeting item and grain quotas) and crop or other marked-up prices above quota.

Available input files:
- data/commodities.csv (commodity, groups, yield_jin, crop_cost, straw_y, proc_price, quota, upland_y, pur_price, pur_limit, fert_cost, chem_crop, chem_qsa, chem_aqsa, n_pct, p2o5_pct, k2o_pct, soil_p2o5, soil_k2o, inr, iwr).
- data/mcp.csv (sequence, high_ok, crop, share); data/periods.csv (period, days, adj); data/labor.csv (period, crop, gongs); data/pig_io.csv (activity, cost, commodity, coef).
- data/upland_req.csv (crop, en, kg_per_mu); data/nutrients.csv (en, mult); data/fert_nutrients.csv (fert, nh, pct, en, util); data/recipes.csv (commodity, fert, tons).
- data/parameters.csv (parameter, value: paddy, upland, muperha, jinperkg, grainquota, lsup, kc, hdr, aqs_crop, aqs_other, hyield_mult, rapesc_ratio, gmseed_ratio).
