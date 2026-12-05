A company coordinates production, two-echelon distribution, and inventory storage across an ordered sequence of months. Goods are manufactured at production facilities, shipped along allowed first-echelon links to regional distribution centers, and forwarded from distribution centers along allowed second-echelon links to customer zones. Quantities may be fractional.

In every month, each facility produces on a normal shift within its minimum and maximum normal output bounds, and may also produce on overtime up to its overtime capacity. All units produced at a facility in a month (normal plus overtime) must be shipped out to connected distribution centers in that same month. A facility's unit normal-shift production cost in a month equals its base normal cost plus that month's normal-cost increment, and its unit overtime cost equals its base overtime cost plus that month's overtime-cost increment.

At each distribution center, monthly handling equals the ending storage carried over from the preceding month (zero before the first month) plus inbound shipments arriving from facilities in that month. Monthly handling at a center cannot exceed the center's maximum handling/inventory capacity. Outbound shipments to connected customer zones are drawn from this handled stock, and the remaining units stay in ending storage at a per-unit monthly holding cost. In the final month of the horizon, ending storage at every distribution center must be at least a required minimum final inventory.

For each customer zone, the company selects a single constant monthly delivery level within that zone's minimum and maximum demand bounds, and total inbound shipments to the zone must equal that chosen demand level in every month. Each unit delivered to a zone in a month earns the zone's base unit revenue multiplied by that month's revenue factor. Total profit equals total sales revenue minus first- and second-echelon shipping costs, normal and overtime production costs, and end-of-month storage holding costs, plus a fixed profit offset. Maximize total profit.

Available input files (paths relative to working directory):
- data/facilities.csv — one row per production facility. Columns: facility, min_prod, max_prod, over_prod, prod_cost, over_cost.
- data/distribution_centers.csv — one row per distribution center. Columns: center, max_invent, hold_cost.
- data/customer_zones.csv — one row per customer zone. Columns: zone, min_demand, max_demand, revenue.
- data/months.csv — months in chronological order. Columns: month, revenue_factor, normal_cost_add, overtime_cost_add.
- data/first_echelon_costs.csv — allowed facility-to-center shipping links. Columns: facility, center, unit_cost.
- data/second_echelon_costs.csv — allowed center-to-zone shipping links. Columns: center, zone, unit_cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains min_final_inventory, fixed_profit_offset.
