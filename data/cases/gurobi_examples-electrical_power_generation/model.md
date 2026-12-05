Sets
- K: thermal generator types (thermal_types.csv: type)
- T: periods in chronological order (periods.csv: period); t−1 is the previous period, and for the reservoir the predecessor of the first period is the last period (cyclic)
- U: hydro units (hydro_units.csv: unit)

Parameters
- N_k: available units of type k (thermal_types.csv: available_units)
- Pmin_k, Pmax_k: min / max output per running unit in MW (min_output_mw, max_output_mw)
- B_k: cost per hour per running unit (base_cost_per_hour); C_k: cost per MW-hour above minimum (cost_per_mw_hour_above_min); S_k: start-up cost (startup_cost)
- L_t: length of period t in hours (periods.csv: hours); D_t: demand in MW (demand_mw)
- Q_u: hydro output in MW (hydro_units.csv: output_mw); H_u: cost per hour (cost_per_hour); R_u: reservoir drop in m per hour (height_reduction_m_per_hour); G_u: start-up cost (startup_cost)
- n0: units of each type running before the first period; ρ: reserve factor; E: pumping MWh per meter of level (parameters.csv)

Variables
- n_kt ∈ ℤ, n_kt ≥ 0: units of type k running in period t
- s_kt ∈ ℤ, s_kt ≥ 0: units of type k started in period t
- p_kt ≥ 0: total output of type k in period t (MW)
- h_ut ∈ {0,1}: hydro unit u running in t; hs_ut ∈ {0,1}: hydro unit u started in t
- pump_t ≥ 0: pumping load in t (MW); level_t ≥ 0: reservoir level at end of t (m)

Objective
- min Σ_{k∈K} Σ_{t∈T} [ B_k L_t n_kt + C_k L_t (p_kt − Pmin_k n_kt) + S_k s_kt ] + Σ_{u∈U} Σ_{t∈T} [ H_u L_t h_ut + G_u hs_ut ]

Constraints
- Availability: n_kt ≤ N_k, ∀ k∈K, t∈T
- Output range: Pmin_k n_kt ≤ p_kt ≤ Pmax_k n_kt, ∀ k∈K, t∈T
- Demand: Σ_{k∈K} p_kt + Σ_{u∈U} Q_u h_ut ≥ D_t + pump_t, ∀ t∈T
- Reserve: Σ_{k∈K} Pmax_k n_kt ≥ ρ D_t − Σ_{u∈U} Q_u, ∀ t∈T
- Reservoir (cyclic): level_t = level_{t−1} + L_t pump_t / E − Σ_{u∈U} R_u L_t h_ut, ∀ t∈T
- Thermal start-up: n_{k,first} ≤ n0 + s_{k,first}; n_kt ≤ n_{k,t−1} + s_kt, ∀ k∈K, t∈T∖{first}
- Hydro start-up: h_{u,first} ≤ hs_{u,first}; h_ut ≤ h_{u,t−1} + hs_ut, ∀ u∈U, t∈T∖{first}
