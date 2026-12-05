Sets
- C: candidate crops (data/crops.csv: crop)
- T: calendar months (data/months.csv: month)

Parameters
- yld_c, pr_c, mc_c: yield (tons/ha), selling price ($/ton), and miscellaneous cash cost ($/ha) of crop c (data/crops.csv: yield_tons_per_ha, price_per_ton, misc_cost_per_ha)
- lr_{t,c}: land occupation (ha/ha) of crop c in month t, 0 if absent (data/land_requirements.csv: land_req)
- lb_{t,c}: labor requirement (days/ha) of crop c in month t, 0 if absent (data/labor_requirements.csv: labor_req)
- land, famlab, owage, twage: farm land area (ha), monthly family labor endowment (days), off-farm hire-out wage ($/day), and temporary labor wage ($/day) (data/parameters.csv: value)

Variables
- xcrop_c ≥ 0, continuous: area planted to crop c in hectares, ∀ c ∈ C
- flab_t ≥ 0, continuous: family labor used on the farm in month t in days, ∀ t ∈ T
- fout_t ≥ 0, continuous: family labor hired out off-farm in month t in days, ∀ t ∈ T
- tlab_t ≥ 0, continuous: temporary labor hired in month t in days, ∀ t ∈ T

Objective
- max Σ_{c∈C} (yld_c · pr_c − mc_c) · xcrop_c + Σ_{t∈T} owage · fout_t − Σ_{t∈T} twage · tlab_t

Constraints
- Monthly land limit: Σ_{c∈C} lr_{t,c} · xcrop_c ≤ land, ∀ t ∈ T
- Monthly labor requirement: Σ_{c∈C} lb_{t,c} · xcrop_c − flab_t − tlab_t ≤ 0, ∀ t ∈ T
- Monthly family labor allocation: flab_t + fout_t = famlab, ∀ t ∈ T
