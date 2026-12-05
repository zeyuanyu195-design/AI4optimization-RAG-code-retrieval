Sets
- E: energy technologies (data/energies.csv: energy)
- U: generating units (data/units.csv: unit)
- T = {1, …, |T|}: ordered planning periods indexed by 1-based position t (data/demands.csv: period)

Parameters
- e_u ∈ E: energy technology of unit u (units.csv: energy)
- κ_e: CO2 emission cost per unit of generation for technology e (energies.csv: co2_cost), giving unit CO2 rate c^{co2}_u = κ_{e_u}
- p^0_u: initial pre-horizon generation of unit u (units.csv: initial)
- P^{min}_u, P^{max}_u: minimum and maximum generation of unit u when online (units.csv: min_gen, max_gen; operating_max_gen is unused)
- L_u, D_u: minimum uptime and minimum downtime in periods (units.csv: min_uptime, min_downtime)
- R^{up}_u, R^{dn}_u: maximum ramp-up and ramp-down per period (units.csv: ramp_up, ramp_down)
- c^{st}_u, c^{fx}_u, c^{var}_u: startup cost, fixed per-period online cost, and variable generation cost of unit u (units.csv: start_cost, fixed_cost, variable_cost)
- d_t: electricity demand in period t (demands.csv: demand)

Variables
- x_{u,t} ∈ {0, 1}: 1 if unit u is online in period t, ∀ u ∈ U, t ∈ T
- v_{u,t} ∈ {0, 1}: 1 if unit u is turned on in period t, ∀ u ∈ U, t ∈ T
- w_{u,t} ∈ [0, 1], continuous: 1 if unit u is turned off in period t, ∀ u ∈ U, t ∈ T
- p_{u,t} ≥ 0, continuous: power output of unit u in period t, ∀ u ∈ U, t ∈ T

Objective
- min Σ_{u∈U} Σ_{t∈T} [c^{fx}_u · x_{u,t} + c^{st}_u · v_{u,t} + (c^{var}_u + c^{co2}_u) · p_{u,t}]

Constraints
- Generation limits: P^{min}_u · x_{u,t} ≤ p_{u,t} ≤ P^{max}_u · x_{u,t}, ∀ u ∈ U, t ∈ T
- Initial state (p^0_u > 0): v_{u,1} = 0 and w_{u,1} + x_{u,1} = 1, ∀ u ∈ U with p^0_u > 0
- Initial state (p^0_u = 0): v_{u,1} − x_{u,1} = 0 and w_{u,1} = 0, ∀ u ∈ U with p^0_u = 0
- Initial ramping: p_{u,1} − p^0_u ≤ R^{up}_u and p^0_u − p_{u,1} ≤ R^{dn}_u, ∀ u ∈ U
- Inter-period ramping: p_{u,t} − p_{u,t−1} ≤ R^{up}_u and p_{u,t−1} − p_{u,t} ≤ R^{dn}_u, ∀ u ∈ U, t ∈ {2, …, |T|}
- Startup/shutdown logic: x_{u,t} − x_{u,t−1} − v_{u,t} ≤ 0 and x_{u,t−1} − x_{u,t} + v_{u,t} − w_{u,t} = 0, ∀ u ∈ U, t ∈ {2, …, |T|}
- Minimum uptime: Σ_{k=t−L_u+1}^{t} v_{u,k} ≤ x_{u,t}, ∀ u ∈ U, t ∈ {L_u + 1, …, |T|}
- Minimum downtime: Σ_{k=t−D_u+1}^{t} w_{u,k} ≤ 1 − x_{u,t}, ∀ u ∈ U, t ∈ {D_u + 1, …, |T|}
- Period demand: Σ_{u∈U} p_{u,t} ≥ d_t, ∀ t ∈ T
