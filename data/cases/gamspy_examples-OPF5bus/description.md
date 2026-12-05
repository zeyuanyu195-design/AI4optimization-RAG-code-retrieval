A transmission system operator dispatches thermal generating units across a multi-bus AC transmission network using a lossless DC Optimal Power Flow (DC-OPF) formulation on a per-unit power base to serve fixed active-power bus loads at minimum total hourly generation cost.

Each network bus has a known active-power load (in MW) and an indicator specifying whether it serves as the reference (slack) bus. Each generating unit is connected to a designated bus, has minimum and maximum active-power output limits (in MW), and incurs a constant marginal generation cost (in dollars per MWh). Undirected transmission branches connect pairs of buses; every branch is bidirectional and symmetric, characterized by its series per-unit reactance and its bidirectional thermal active-power flow limit (in MW).

All active-power generation outputs, bus loads, and branch power flows are normalized into per-unit quantities by dividing MW values by the system MVA base (`sbase_mva`). Voltage phase angles (in radians) are fixed to zero at the slack bus and bounded between minus and plus the maximum phase-angle limit (`max_angle_rad`) at all non-slack buses. For every directed neighbor pair `(i, j)` induced by an undirected branch `{i, j}`, the per-unit active-power flow from bus `i` to bus `j` equals the branch susceptance (`1 / reactance_pu`) multiplied by the phase-angle difference `delta_i - delta_j`, and must stay within plus or minus its per-unit thermal flow limit. At every bus, total per-unit generation connected to that bus minus net outgoing per-unit branch flows to all adjacent buses must equal that bus's per-unit load.

Determine the per-unit generator outputs, bus voltage angles, and directed branch flows that minimize total hourly generation cost (`cost_per_mwh * sbase_mva * Pg`).

Available input files:
- data/buses.csv — network buses. Columns: bus, is_slack (1 for slack reference bus, 0 otherwise), load_mw (active-power demand in MW).
- data/generators.csv — generating units. Columns: generator, bus, cost_per_mwh (marginal dispatch cost in \$/MWh), pmin_mw, pmax_mw.
- data/branches.csv — undirected transmission lines. Columns: from_bus, to_bus, reactance_pu (per-unit series reactance), limit_mw (thermal capacity in MW).
- data/parameters.csv — scalar parameters. Columns: parameter, value (sbase_mva, max_angle_rad).
