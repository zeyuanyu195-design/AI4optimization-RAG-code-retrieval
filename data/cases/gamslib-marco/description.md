An owner-operated oil refinery schedules daily crude oil purchases, processing unit operations, intermediate material purchases, product blending, and final product sales (all flow quantities measured in thousands of barrels per day) to maximize net daily profit.

The refinery can purchase several crude oils, each subject to a daily purchase upper bound and a per-barrel purchase price. Purchased crude enters refinery processes (such as atmospheric distillation, naphtha reforming, catalytic cracking, and hydrotreating), which consume crude oil or intermediate streams (negative input-output coefficients) and yield intermediate streams (positive input-output coefficients) on a crude-specific basis, incurring a per-barrel process operating cost. Certain domestic intermediate materials may also be purchased directly at a fixed per-barrel price and attributed to either crude stream. Productive units have fixed daily capacities, and processes consume unit capacity according to given utilization rates.

Intermediate streams are blended into final products only along allowed product-intermediate blending pairs. Every final product's sales volume must equal the total volume of allowed intermediates blended into it. Blended final products must also satisfy lower and upper linear quality specifications (such as minimum octane and maximum vapor pressure, density, or sulfur content), where an intermediate's blending attribute is taken from general crude-independent blend attributes when specified there and otherwise from crude-specific blend attributes (zero if unspecified). Total daily profit equals revenue from final product sales minus crude oil purchase cost, domestic intermediate purchase cost, and process operating cost.

Available input files (paths relative to working directory):
- data/crudes.csv — crude oils. Columns: crude, price, purchase_limit.
- data/intermediates.csv — intermediate commodities. Columns: intermediate, is_domestic, domestic_price.
- data/final_products.csv — final products. Columns: final_product, price.
- data/processes.csv — refining processes. Columns: process, operating_cost.
- data/units.csv — productive units. Columns: unit, capacity.
- data/io_coefficients.csv — process input-output yields by crude. Columns: crude, commodity, process, coefficient (commodity = "crude" denotes crude feed).
- data/capacity_utilization.csv — unit capacity use per process. Columns: unit, process, utilization.
- data/blending_possibilities.csv — allowed (final_product, intermediate) blending pairs. Columns: final_product, intermediate.
- data/quality_specs.csv — lower and upper product quality limits. Columns: limit_type, final_product, attribute, value.
- data/blend_attributes.csv — crude-independent intermediate quality attributes. Columns: intermediate, attribute, value.
- data/crude_blend_attributes.csv — crude-dependent intermediate quality attributes. Columns: crude, intermediate, attribute, value.
