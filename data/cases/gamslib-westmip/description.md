A planner coordinates sector production, trade, borrowing, and capacity expansions over an extended horizon: a base period, active periods T (after base), and a terminal period (investment periods TB = before terminal).

In each active period, every sector's net Leontief output plus imports (if importable) equals exports (if exportable), base demand, and its share of the consumption increment. Consumption increments grow by at least a minimum annual increase across active periods, and nondecreasing-output sectors cannot shrink. Output cannot exceed capacity in any required unit type; capacity starts at base capacities and accumulates TB expansions, with binary triggers capping expansion at maximum plant size when fixed cost is positive.

Foreign and domestic resources satisfy period balances (at most base endowments at base, zero thereafter): active periods use resources for production, net foreign imports minus exports, and repaying prior debt with interest; TB periods use investment resources, borrow up to the debt limit (unbounded below), and carry unused foreign exchange; any period may convert foreign exchange into domestic resource at a fixed yield.

Using Leontief unit-consumption outputs and reference average investment and resource costs, terminal equations credit terminal savings, split terminal idle capacity across two post-terminal windows (first bounded via first-window years) to value excess capacity, and value terminal net output above main base capacities. Maximize discounted active consumption increments plus perpetuity-discounted terminal savings, utilized-capacity, and offset-shifted excess-capacity values.

Available input files:
- data/periods.csv (period); data/sectors.csv (sector, consumption_share, base_demand, importable, exportable, nondecreasing_output).
- data/resources.csv (resource, is_foreign, base_endowment); data/resource_use.csv (sector, resource, coefficient); data/io_matrix.csv (sector, input_sector, coefficient).
- data/capacity_units.csv (sector, capacity_type, base_capacity, is_main); data/investment_costs.csv (sector, capacity_type, resource, fixed_cost, proportional_cost).
- data/parameters.csv (parameter, value: min_consumption_increase, debt_limit, discount_rate, max_plant_size, reference_capacity_use, domestic_value_of_converted_fx, first_excess_capacity_years, vc3_start_offset, vc8_start_offset).
