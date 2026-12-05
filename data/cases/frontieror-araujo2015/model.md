Sets
- I = {0, ..., num_items - 1}: manufactured items (data/instance.json: num_items).
- T = {0, ..., num_periods - 1}: planning periods (data/instance.json: num_periods).

Parameters
- d_it: demand of item i in period t (demand[i][t]).
- sc_i, hc_i, vc_i: setup cost, unit holding cost, and unit variable production cost of item i (setup_cost[i], holding_cost[i], variable_cost[i]).
- st_i, vt_i: setup time and unit variable production time of item i (setup_time[i], variable_time[i]).
- fc_i: unit cost of initial inventory for item i (initial_inventory_cost[i]).
- cap_t: available machine time capacity in period t (capacity[t]).
- sd_it = sum_{u=t..num_periods-1} d_iu: cumulative remaining demand of item i from period t through the end of the horizon.
- M_it = max(0, min((cap_t - st_i) / vt_i, sd_it)) if vt_i > 0 else max(0, sd_it): tight per-period production upper bound for item i in period t.

Variables
- x_it >= 0, continuous: production quantity of item i in period t, for all i in I, t in T.
- y_it in {0, 1}: 1 if item i is set up in period t, for all i in I, t in T.
- s_{i,-1} >= 0, continuous: initial inventory of item i before period 0, for all i in I.
- s_it >= 0, continuous: inventory of item i at the end of period t, for all i in I, t in T.

Objective
- Minimize total initial-inventory, setup, variable production, and holding costs:
  min sum_{i in I} fc_i * s_{i,-1} + sum_{i in I} sum_{t in T} (sc_i * y_it + vc_i * x_it + hc_i * s_it)

Constraints
- Inventory balance:
  s_{i,t-1} + x_it - s_it = d_it, for all i in I, t in T
- Machine time capacity:
  sum_{i in I} (st_i * y_it + vt_i * x_it) <= cap_t, for all t in T
- Setup forcing:
  x_it - M_it * y_it <= 0, for all i in I, t in T
- Zero terminal inventory:
  s_{i,num_periods-1} = 0, for all i in I
