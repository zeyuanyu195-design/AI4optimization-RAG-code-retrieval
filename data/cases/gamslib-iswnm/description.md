A river-basin authority schedules monthly surface-water flows, irrigation canal diversions, and reservoir storage over an annual cycle of ordered months (wrapping circularly from the last month to the first).

Monthly water balances hold at every node with has_balance = 1 (excluding the sea sink). Directed network arcs carry water from upstream to downstream nodes. Arcs listed in link_canals.csv are capacitated link canals whose monthly flow (in million acre-feet, MAF) is capped at capacity and arrives downstream multiplied by a monthly transfer efficiency; all remaining network arcs are uncapacitated river reaches whose flow arrives downstream minus monthly reach seepage (TAF / taf_per_maf; negative values denote groundwater inflow).

For each link canal of length (in canal miles of canal_mile_feet feet) and width (feet), a width factor ftn is linearly interpolated on width_curve.csv (segment width_input <= width_feet < next width_input). With caf = seconds_per_month / sqft_per_acre, cmft = canal_mile_feet / sqft_per_acre, and philc = length * canal_mile_feet * ftn * permeability * caf, monthly link efficiency is 1 - (length * width * cmft * pan_evap_ft + philc * madjust * (canal_elev_ft - gw_elev_ft)) / (capacity * acre_feet_per_maf).

Each node receives mapped rim-station inflows (MAF), rainfall runoff (TAF / taf_per_maf), and tributary inflows (MAF) keyed to that node, and diverts water into originating irrigation canals up to each canal's head capacity (MAF). Nodes with live_capacity > 0 are reservoirs: end-of-month storage is fixed to initial_storage when is_initial_fixed = 1 and bounded between rule_lo_pct% and rule_up_pct% of live_capacity otherwise, with circular storage change plus reservoir evaporation (TAF / taf_per_maf) entering the node balance. Maximize total end-of-month storage summed over all reservoirs and months.

Available input files (under data/):
- nodes.csv (node, has_balance, live_capacity, initial_storage); months.csv (month, is_initial_fixed); canals.csv (canal, node, capacity).
- arcs.csv (from_node, to_node); link_canals.csv (from_node, to_node, capacity, length_miles, width_feet); width_curve.csv (grid, width_input, loss_output).
- link_monthly.csv (from_node, to_node, month, madjust, pan_evap_ft, canal_elev_ft, gw_elev_ft); river_seepage.csv (from_node, to_node, month, seepage_taf).
- rim_stations.csv (station, node); rim_inflows.csv (station, month, inflow_maf); node_runoff.csv (node, month, runoff_taf); tributaries.csv (node, reach_node, month, inflow_maf).
- reservoir_monthly.csv (node, month, rule_lo_pct, rule_up_pct, evap_loss_taf); parameters.csv (parameter, value: canal_mile_feet, sqft_per_acre, seconds_per_month, permeability, taf_per_maf, acre_feet_per_maf).
