Sets
- I = {0, ..., NI - 1}: items (data/instance.json: parameters.NI).
- K = {0, ..., NK - 1}: machines (parameters.NK).
- T = {0, ..., NT - 1}: discrete small-bucket periods (parameters.NT).

Parameters
- f, g: uniform setup cost and uniform startup cost (costs.setup_cost_f, costs.startup_cost_g).
- h_i, e_i: unit holding cost and unit backlogging penalty cost for item i in I (costs.holding_cost_h[i], costs.backlogging_cost_e[i]).
- C_k, sigma_k: per-period production capacity and startup capacity loss on machine k in K (machine_data.capacity_C[k], machine_data.startup_time_sigma[k]).
- d_it: demand of item i in period t (demand[i][t]).
- s0_i, r0_i: initial stock and initial backlog of item i before period 0 (initial_conditions.initial_stock_s0[i], initial_backlog_r0[i]); pre-horizon setups y_{ik,-1} = 0.

Variables
- x_ikt >= 0, continuous: production of item i on machine k in period t, for all i in I, k in K, t in T.
- s_it >= 0, continuous: closing stock of item i in period t, for all i in I, t in T.
- r_it >= 0, continuous: closing backlog of item i in period t, for all i in I, t in T.
- y_ikt in {0, 1}: 1 if machine k is set up for item i in period t, for all i in I, k in K, t in T.
- z_ikt in {0, 1}: 1 if machine k incurs a startup for item i in period t, for all i in I, k in K, t in T.

Objective
- Minimize total setup, startup, holding, and backlogging costs:
  min sum_{i in I} sum_{k in K} sum_{t in T} (f * y_ikt + g * z_ikt) + sum_{i in I} sum_{t in T} (h_i * s_it + e_i * r_it)

Constraints
- Inventory and backlog balance (with s_{i,-1} = s0_i, r_{i,-1} = r0_i):
  s_{i,t-1} - r_{i,t-1} + sum_{k in K} x_ikt - s_it + r_it = d_it, for all i in I, t in T
- Machine capacity with startup loss:
  x_ikt + sigma_k * z_ikt - C_k * y_ikt <= 0, for all i in I, k in K, t in T
- Startup trigger (with y_{ik,-1} = 0):
  z_ikt - y_ikt + y_{ik,t-1} >= 0, for all i in I, k in K, t in T
- Single-item small-bucket setup limit:
  sum_{i in I} y_ikt <= 1, for all k in K, t in T
- Startup bounded by setup:
  z_ikt - y_ikt <= 0, for all i in I, k in K, t in T
- Strengthened setup-startup linking (with y_{ik,-1} = 0):
  y_{ik,t-1} + z_ikt + sum_{j in I: j != i} (y_jkt - z_jkt) <= 1, for all i in I, k in K, t in T
