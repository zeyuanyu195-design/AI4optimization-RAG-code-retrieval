Sets
- T: demand blocks in chronological order, treated cyclically; prev(t) is the block before t, and the block before the first one is the last one (demand_blocks.csv: block)
- G: generator types (generator_types.csv: generator_type)

Parameters
- D_t: demand in block t, 1000 MW (demand_blocks.csv: demand_thousand_mw)
- h_t: duration of block t in hours (demand_blocks.csv: duration_hours)
- m_g, M_g: minimum / maximum output per unit, 1000 MW (generator_types.csv: min_output_thousand_mw, max_output_thousand_mw)
- c_g: hourly cost per unit running at minimum output (generator_types.csv: cost_at_min_per_hour)
- e_g: extra cost per MW per hour above minimum (generator_types.csv: extra_cost_per_mw_hour)
- s_g: start-up cost per unit (generator_types.csv: startup_cost)
- N_g: number of units available (generator_types.csv: units_available)
- ρ: spinning reserve factor (parameters.csv: spinning_reserve_factor)

Variables
- x_gt free, continuous: total output of type g in block t (1000 MW), ∀ g ∈ G, t ∈ T
- n_gt ∈ {0,…,N_g} integer: number of units of type g running in block t
- u_gt ≥ 0, continuous: number of units of type g started at the beginning of block t

Objective
- min Σ_{g∈G} Σ_{t∈T} [ h_t·c_g·n_gt + s_g·u_gt + 1000·h_t·e_g·(x_gt − m_g·n_gt) ]

Constraints
- Demand: Σ_{g∈G} x_gt ≥ D_t, ∀ t ∈ T
- Spinning reserve: Σ_{g∈G} M_g·n_gt ≥ ρ·D_t, ∀ t ∈ T
- Start-ups: u_gt ≥ n_gt − n_{g,prev(t)}, ∀ g ∈ G, t ∈ T
- Minimum output: x_gt ≥ m_g·n_gt, ∀ g ∈ G, t ∈ T
- Maximum output: x_gt ≤ M_g·n_gt, ∀ g ∈ G, t ∈ T
