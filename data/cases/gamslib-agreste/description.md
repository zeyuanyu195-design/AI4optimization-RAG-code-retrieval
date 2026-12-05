A medium-sized farm plans cropping, livestock feeding, land downgrading, family self-consumption, crop sales, and labor hiring under revenue risk.

Land types have initial hectare endowments; any type with a downgrades_to target may be downgraded one-for-one into that target type. Cropping activities operate on (activity, land_type) pairs with positive yields, subject to optional upper area limits. On cropland types (is_cropland = 1), an activity uses 1 ha per ha planted unless it produces a crop flagged exempts_cropland = 1 (0 ha used); livestock regimes also use land per head.

Cropping yields (kg/ha divided by 1000 for tons) cover commercial sales plus on-farm consumption across bundle options whose weights sum to one. Each cropping activity incurs per-ha technology cost summed over its listed inputs. Monthly cropping and livestock labor demand (man-days) cannot exceed family labor (capped at family_labor_limit per month), temporary labor, plus man_days_per_month times permanent workers. Cash outlays—technology costs, livestock rations, veterinary costs, temporary wages (temp_wage_per_month / man_days_per_month per man-day), and permanent wages—cannot exceed working_capital_limit.

For crops with historical revenue series over sample years, let ravg_c be the mean revenue across sample years; year y's per-ton price deviation is 1000 * price_per_kg_c * (revenue_per_ha_{c,y} / ravg_c - 1). Annual sales-weighted deviation equals positive minus negative deviation. Maximize net farm income: livestock revenue (livestock_price per head), crop sales (1000 * price_per_kg per ton), and self_consumption_value times consumption bundles, minus family/temporary/permanent labor, rations, veterinary, and technology costs, minus (risk_factor / number of sample years) times total positive and negative deviations.

Available input files (under data/):
- land_types.csv (land_type, endowment_ha, is_cropland, downgrades_to); crops.csv (crop, price_per_kg, exempts_cropland)
- crop_yields.csv (activity, crop, land_type, yield_kg_per_ha); crop_limits.csv (activity, land_type, max_area_ha)
- technology_costs.csv (activity, input_type, cost_per_ha); crop_labor.csv (activity, month, man_days_per_ha)
- livestock_rations.csv (regime, ration_cost_per_head); livestock_land.csv (land_type, regime, ha_per_head); livestock_labor.csv (month, regime, man_days_per_head)
- consumption_bundles.csv (crop, bundle, tons_per_bundle); crop_revenue_history.csv (crop, year, revenue_per_ha)
- parameters.csv (parameter, value: family_wage_per_month, temp_wage_per_month, perm_wage_per_year, self_consumption_value, working_capital_limit, family_labor_limit, livestock_price, vet_cost_per_head, man_days_per_month, risk_factor)
