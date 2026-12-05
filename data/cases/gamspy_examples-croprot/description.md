A farm plans annual corn and soybean planting decisions across a set of agricultural fields over a multi-year horizon starting from a known base-year crop assignment followed by consecutive planning years. Each field has a fixed acreage and a binary indicator specifying whether it was planted with corn in the base year; in every planning year, each field must be planted entirely with either corn or soybeans.

Planting corn earns a per-acre corn margin, whereas planting soybeans earns a per-acre soybean margin. In addition, switching crops on a field between consecutive years (planting corn when the prior year was soybeans, or soybeans when the prior year was corn — an exclusive-or relationship between consecutive years' corn indicators) earns a per-acre crop rotation benefit. Every planning year requires planting at least a contracted minimum total corn acreage for ethanol delivery, while total harvested corn acreage in any planning year cannot exceed the farm's annual grain dryer capacity. Maximize total net profit plus rotation benefits across all fields and planning years.

Available input files:
- data/fields.csv — field sizes and base-year crop status: field, acres, initial_corn (1 if corn in base year, 0 if soybeans).
- data/years.csv — ordered horizon years and annual corn contracts: year, is_planning (0 for base year, 1 for planning years), min_corn_acres.
- data/parameters.csv — scalar parameters (parameter, value): margin_corn, margin_soy, rotation_benefit, dryer_capacity.
