Sets
- C: crops (crops.csv: crop); H: livestock types (livestock.csv: livestock)
- T: ordered seasons (seasons.csv: season), with cyclic predecessor prev(t)
- N: nutrients (nutrients.csv: nutrient), N_{tr} = {n ∈ N : eff_n > 0}

Parameters
- p_c, br_c, u_c (crops.csv: price, third_season_bullock, max_acres or +∞ if blank)
- gm_h, ba_h (livestock.csv: gross_margin, third_season_bullock_avail)
- waf_t, flab_t (seasons.csv: free_water_per_acre, max_family_labor)
- rc_n, eff_n (nutrients.csv: ration_cost, transfer_efficiency)
- A_{f,τ,c} (crop_io.csv: value), B_{f,τ,h} (livestock_io.csv: value), 0 if absent
- fsize, wc, lc, C^{max}, wp^{up}, dc (parameters.csv: farm_size, water_cost, labor_cost, max_credit, max_water_purchase, draft_cost)
- crev_c = −p_c · A_{yield,annual,c}; wav_t = fsize · waf_t

Variables
- 0 ≤ xcrop_c ≤ u_c (∀ c ∈ C); 0 ≤ wpurchase_t ≤ wp^{up}, xlabor_t ≥ 0 (∀ t ∈ T)
- xrations_{n,t} ≥ 0 (∀ n ∈ N, t ∈ T); xtransf_{n,t} ≥ 0 (∀ n ∈ N_{tr}, t ∈ T)
- dhire ≥ 0; xlivestk_h ≥ 0 (∀ h ∈ H); all continuous

Objective
- max Σ_{c∈C} crev_c xcrop_c + Σ_{h∈H} gm_h xlivestk_h − lc Σ_{t∈T} xlabor_t − wc Σ_{t∈T} wpurchase_t − Σ_{n∈N} Σ_{t∈T} rc_n xrations_{n,t} − dc · dhire

Constraints
- Land: Σ_{c∈C} A_{landuse,t,c} xcrop_c ≤ fsize, ∀ t ∈ T
- Water: Σ_{c∈C} A_{irrwat,t,c} xcrop_c − wpurchase_t ≤ wav_t, ∀ t ∈ T
- Labor: Σ_{c∈C} A_{labor,t,c} xcrop_c + Σ_{h∈H} B_{labor,t,h} xlivestk_h − xlabor_t ≤ flab_t, ∀ t ∈ T
- Draftpower: Σ_{c∈C} A_{draftpower,t,c} xcrop_c + Σ_{h∈H} B_{draftpower,t,h} xlivestk_h ≤ 0, ∀ t ∈ T
- Bullock: Σ_{c∈C} br_c xcrop_c − Σ_{h∈H} ba_h xlivestk_h − dhire ≤ 0
- Credit: Σ_{c∈C} A_{credit,annual,c} xcrop_c + Σ_{h∈H} B_{credit,annual,h} xlivestk_h + Σ_{n∈N} Σ_{t∈T} rc_n xrations_{n,t} + lc Σ_{t∈T} xlabor_t + wc Σ_{t∈T} wpurchase_t + dc · dhire ≤ C^{max}
- Nutrients: −Σ_{c∈C} A_{n,t,c} xcrop_c + [eff_n xtransf_{n,prev(t)}]_{n∈N_{tr}} + xrations_{n,t} − Σ_{h∈H} B_{n,t,h} xlivestk_h ≥ 0, ∀ n ∈ N, t ∈ T
