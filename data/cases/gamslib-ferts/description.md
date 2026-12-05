A national fertilizer sector plans annual chemical process levels, domestic raw-material purchases, imported raw-material and final-fertilizer supplies, and plant-to-region shipments to meet regional fertilizer demands at minimum total annual cost.

Five plants operate productive units whose daily design capacities are scaled by `days_factor` and capped at `utilization`. A process can run at a plant if it is not excluded there and every productive unit it uses has positive capacity at that plant. Process net outputs (positive input-output coefficients for outputs, negative for inputs) plus imported and domestic raw-material inflows at each plant must cover outbound final-product shipments.

Domestic raw materials are priced by plant-specific tariffs or uniform `misc_cost_le` rates (which override across all plants when positive) and may be purchased where an operable process consumes them and a positive domestic price exists. Imported raw materials (where consumed by an operable process and priced on the world market) and imported final fertilizers incur CIF USD prices converted at `exchange_rate` plus inland freight. Road freight from plants or the `abu-kir` port to regions costs `road_fixed_le + road_per_km_le * distance_km` when distance is positive (zero otherwise), and raw-material import haulage to a plant adds `barge_fixed_le + barge_per_km_le * barge_km` (if `barge_km > 0`) plus `road_fixed_le + road_per_km_le * road_km` (if `road_km > 0`). Positive regional final-fertilizer demands are met by producing plants plus imports.

Available input files (under `data/`):
- `commodities.csv` (`commodity, is_final, is_raw, import_price_usd, misc_cost_le`); `plants.csv` (`plant, barge_km, road_km`)
- `demand.csv` (`region, commodity, demand_ktpy`); `road_distances.csv` (`region, origin, distance_km`)
- `io_coefficients.csv` (`commodity, process, coeff`); `capacity_utilization.csv` (`unit, process, coeff`)
- `design_capacity.csv` (`plant, unit, capacity_tpd`); `process_exclusions.csv` (`process, plant`)
- `domestic_prices.csv` (`plant, commodity, price_le`); `parameters.csv` (`parameter, value`)
