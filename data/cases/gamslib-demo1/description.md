A smallholder farm plans annual crop areas (in hectares) across candidate crops and monthly labor allocations (in man-days) over the twelve months of the year to maximize net annual farm income (in dollars).

Each hectare planted to a crop occupies a specified fraction of a hectare of farm land in each month of its growing cycle and requires a specified number of man-days of farm labor in each active month. In every month, total land occupied across all crops cannot exceed the farm's available land area, and total crop labor required cannot exceed on-farm family labor plus hired temporary labor for that month.

Each month, the household has a fixed endowment of family labor days, which must be split completely between working on the farm and hiring out off-farm at a fixed daily hire-out wage rate. Additional temporary labor may be hired in any month without upper limit at a fixed daily temporary-labor wage rate. Each crop produces a given yield in tons per hectare, earns a selling price per ton (zero for unsold fodder crops), and incurs miscellaneous cash input costs per hectare. Net annual farm income equals crop production revenue plus off-farm family labor earnings minus temporary labor wage costs and miscellaneous crop cash costs. All decision quantities are continuous and nonnegative.

Available input files (paths relative to working directory):
- data/crops.csv — candidate crops. Columns: crop, yield_tons_per_ha, price_per_ton, misc_cost_per_ha.
- data/months.csv — calendar months. Columns: month.
- data/land_requirements.csv — monthly land occupation per hectare of crop. Columns: month, crop, land_req.
- data/labor_requirements.csv — monthly labor requirement (man-days) per hectare of crop. Columns: month, crop, labor_req.
- data/parameters.csv — scalar farm parameters. Columns: parameter, value (land, famlab, owage, twage).
