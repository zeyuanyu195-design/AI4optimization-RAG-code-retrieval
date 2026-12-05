Sets
- T = {0, …, |T| − 1}: ordered discrete time steps (data/tariffs.csv: period), with final step t_last = |T| − 1

Parameters
- p_t^{imp}: grid import price in €/kWh at step t ∈ T (tariffs.csv: import_price)
- p_t^{exp}: grid export price in €/kWh at step t ∈ T (tariffs.csv: export_price)
- Δt: step duration in hours (parameters.csv: dt_h)
- E_{max}: usable battery energy capacity in kWh (parameters.csv: e_max_kwh)
- P_{max}: maximum charging and discharging power in kW (parameters.csv: p_max_kw)
- η_{ch}, η_{dis}: charging and discharging efficiencies (parameters.csv: eta_ch, eta_dis)
- E_0: initial battery state of charge in kWh (parameters.csv: soc_initial_kwh)
- E_{term}: minimum terminal battery state of charge in kWh (parameters.csv: soc_terminal_kwh)

Variables
- 0 ≤ x_t^{ch} ≤ P_{max}, continuous: battery charging power in kW at step t, ∀ t ∈ T
- 0 ≤ x_t^{dis} ≤ P_{max}, continuous: battery discharging power in kW at step t, ∀ t ∈ T
- 0 ≤ E_t ≤ E_{max}, continuous: end-of-step battery state of charge in kWh at step t, ∀ t ∈ T

Objective
- max Σ_{t∈T} Δt · (p_t^{exp} · x_t^{dis} − p_t^{imp} · x_t^{ch})

Constraints
- Initial state-of-charge balance: E_0^{var} − η_{ch} · Δt · x_0^{ch} + (Δt / η_{dis}) · x_0^{dis} = E_0 (for t = 0)
- Intertemporal state-of-charge balance: E_t − E_{t−1} − η_{ch} · Δt · x_t^{ch} + (Δt / η_{dis}) · x_t^{dis} = 0, ∀ t ∈ T ∖ {0}
- Terminal state-of-charge floor: E_{t_last} ≥ E_{term}
