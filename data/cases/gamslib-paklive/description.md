A farm in Punjab plans crop acreages, livestock herd sizes, seasonal irrigation water purchases, seasonal hired labor, seasonal purchased feed rations, seasonal fodder transfers, and third-season hired draftpower across ordered cropping seasons to maximize annual net return.

Each crop uses seasonal land, irrigation water, labor, and draftpower per acre, requires annual credit per acre, and may produce fodder nutrients and marketable yield (both recorded as negative entries in the crop input–output table, so per-acre crop revenue equals minus crop price times its annual yield entry). Crop acreages are nonnegative continuous quantities subject to optional crop-specific acreage caps. Each livestock type yields an annual gross margin per animal, requires seasonal labor, seasonal nutrients, and annual credit per animal, supplies seasonal draftpower (recorded as negative draftpower entries in the livestock input–output table), and supplies third-season bullock work-days.

In each season, crop land use cannot exceed farm_size; crop irrigation water cannot exceed free farm water (farm_size times free_water_per_acre) plus purchased water (capped at max_water_purchase per season); crop plus livestock labor cannot exceed max_family_labor plus hired labor; and crop draftpower plus livestock net draftpower input cannot exceed zero. For each nutrient and season, crop nutrient output (minus the crop nutrient input–output sum) plus purchased rations plus transfer_efficiency times fodder transferred from the cyclically preceding season must cover livestock nutrient demand (transfer variables carry zero direct cost and enter only with positive transfer_efficiency in the receiving season). Annually, crop third-season bullock demand cannot exceed livestock bullock supply plus hired draftpower, and crop plus livestock annual credit plus all cash input costs (rations, hired labor, purchased water, hired draftpower) cannot exceed max_credit. Maximize crop revenue plus livestock gross margins minus cash input costs.

Available input files:
- data/crops.csv (crop, price, third_season_bullock, max_acres — blank if unbounded).
- data/livestock.csv (livestock, gross_margin, third_season_bullock_avail).
- data/seasons.csv (season, free_water_per_acre, max_family_labor).
- data/nutrients.csv (nutrient, ration_cost, transfer_efficiency).
- data/crop_io.csv (item, period, crop, value); data/livestock_io.csv (item, period, livestock, value).
- data/parameters.csv (parameter, value: farm_size, water_cost, labor_cost, max_credit, max_water_purchase, draft_cost).
