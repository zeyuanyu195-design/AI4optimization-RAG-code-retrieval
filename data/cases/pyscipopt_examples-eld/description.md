A power system operator dispatches active power generation across a fleet of thermal generating units to meet a fixed total system load demand at minimum total fuel cost. Each generating unit must operate between its minimum and maximum power output limits, and the sum of power outputs across all units must equal the system demand.

Each unit's fuel cost curve includes a quadratic base fuel cost plus a non-convex valve-point loading ripple term:
  cost_u(p) = a_u + b_u * p + c_u * p^2 + |e_u * sin(f_u * (p_min,u - p))|.
To formulate a piecewise-linear lower-envelope mixed-integer linear model, each unit's operating range [p_min,u, p_max,u] is partitioned at valve points separated by pi / f_eff,u (where f_eff,u = f_u if f_u != 0 else pi / (p_max,u - p_min,u)), and each valve interval is subdivided into n equal subintervals of width pi / (f_eff,u * n), stopping at p_max,u (using tolerance 1e-12 when checking whether a valve point has reached p_max,u).

Each unit's power output and approximated fuel cost are interpolated as a convex combination of its ordered breakpoints (X_{u,k}, Y_{u,k}), constrained so that nonzero interpolation weights can occur only on at most two adjacent breakpoints (a single active linear segment, encoded via logarithmic Gray-code binary segment-selection variables). Determine each unit's power output and piecewise-linear fuel cost to satisfy system demand at minimum total fuel cost.

Available input files:
- data/units.csv — thermal generator cost coefficients and operating bounds. Columns: unit, a, b, c, e, f, p_min, p_max.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains demand and num_subintervals.
