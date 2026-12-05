An offshore wind farm is being built off the coast. Its network consists of wind turbines, which generate power, transfer stations, which collect power from several turbines and pass it on, and power stations on the coast, which absorb all the electricity and feed it into the grid. Each location has a net power supply in megawatts: positive at turbines, zero at transfer stations and negative (a demand) at the coastal power stations.

Power can only move along candidate underwater cables. Each candidate cable connects one location to another, carries power only in its listed direction, and has a maximum capacity in megawatts. Laying a cable incurs a one-off fixed installation cost, and every megawatt transported along an installed cable incurs a per-megawatt flow cost (thicker cables are needed for larger currents). Power can only flow through cables that are installed, and the flow on a cable may be fractional.

Decide which cables to lay and how much power to send through each so that, at every location, the power leaving minus the power entering equals that location's net supply, no cable carries more than its capacity, and the total of installation costs plus flow costs is as small as possible.

Available input files (paths relative to working directory):
- data/locations.csv — one row per network location. Columns: location, supply_mw (net power supplied; negative values are power absorbed by coastal stations).
- data/cables.csv — one row per candidate directed cable. Columns: from_location, to_location, capacity_mw, flow_cost_per_mw, fixed_install_cost.
