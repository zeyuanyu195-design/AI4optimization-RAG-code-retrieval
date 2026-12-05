A terminal drayage dispatcher pairs short-haul container transport orders one-to-one with available chassis and schedules bounded event timestamps to minimize total assignment cost.

There are `N` zero-based orders (`0, ..., N - 1`) and `M` zero-based chassis (`0, ..., M - 1`). Every order must be assigned to one chassis and every chassis must serve one order. Explicit pairing costs are given in `assignment_costs.csv`, while any unlisted `(order_id, chassis_id)` pair incurs `baseline_assignment_cost`. Each event timestamp `time_id` in `time_bounds.csv` is a continuous variable restricted to `[lower_bound, upper_bound]`.

Operational timing policies are specified by two rule tables whose comparison sense codes (`G` for `>=`, `L` for `<=`, `E` for `=`) and shared constants come from `problem_structure.csv`:
1. Each row in `pair_time_link_rules.csv` links order `o` (`order_id`), its designated primary chassis `o`, an alternative chassis `a` (`chassis_alternative`), and timestamps `time_from`, `time_to` via `(t[time_to] - t[time_from]) + fixed_choice_coefficient * x[o, o] - pair_time_link_big_m * x[o, a]` compared against `rhs` using `pair_time_link_default_sense`.
2. Each row in `chassis_time_rules.csv` links timestamp `time_id` and total usage of `chassis_id` across the subset of orders listed in `order_groups.csv` via `t[time_id] + assignment_coefficient * sum_{o in G} x[o, chassis_id]` compared against `chassis_time_default_rhs` using `chassis_time_default_sense`.

Minimize total assignment cost across all selected `(order_id, chassis_id)` pairs.

Available input files:
- data/problem_structure.csv: parameter, value (`N`, `M`, `num_time_vars`, `baseline_assignment_cost`, `pair_time_link_default_sense`, `pair_time_link_big_m`, `chassis_time_default_sense`, `chassis_time_default_rhs`, etc.).
- data/assignment_costs.csv: order_id, chassis_id, cost.
- data/time_bounds.csv: time_id, lower_bound, upper_bound.
- data/pair_time_link_rules.csv: rhs, order_id, chassis_alternative, time_from, time_to, fixed_choice_coefficient.
- data/chassis_time_rules.csv: chassis_id, time_id, assignment_coefficient.
- data/order_groups.csv: order_id.
