Sets
- P: power plants (plants.csv: plant); P_N ⊆ P: must-run (nuclear) plants, whose plant_type has must_run = 1 (plant_types.csv)
- H: hours 1..24 in order (demand.csv: hour); h−1 is the previous hour

Parameters
- d_h: demand in hour h, MWh (demand.csv: demand_mwh)
- c_i: capacity of plant i, MWh per hour (plants.csv: capacity_mwh)
- m_i: minimum output fraction, r_i: ramp fraction, from the plant's type (plant_types.csv: min_output_fraction, ramp_fraction)
- f_i: fuel cost per MWh, o_i: operating cost per hour on, s_i: start-up cost, from the plant's fuel type (fuel_costs.csv); shut-down cost t_i = s_i
- a_ih: health cost per MWh of plant i in hour h (health_costs.csv: health_cost_per_mwh; 0 if not listed)

Variables
- z_ih ≥ 0: generation of plant i in hour h (MWh)
- u_ih ∈ {0,1}: plant i on in hour h
- v_ih ∈ {0,1}: plant i started up in hour h
- w_ih ∈ {0,1}: plant i shut down in hour h

Objective
- min Σ_{i∈P} Σ_{h∈H} [ (f_i + a_ih) z_ih + o_i u_ih + s_i v_ih + t_i w_ih ]

Constraints
- Demand: Σ_{i∈P} z_ih = d_h, ∀ h∈H
- Capacity: m_i c_i u_ih ≤ z_ih ≤ c_i u_ih, ∀ i∈P, h∈H
- Must-run: z_ih ≥ m_i c_i, ∀ i∈P_N, h∈H
- Ramping: −r_i c_i ≤ z_ih − z_{i,h−1} ≤ r_i c_i, ∀ i∈P, h∈H, h > 1
- Start/stop consistency: v_ih ≤ u_ih and w_ih ≤ 1 − u_ih, ∀ i∈P, h∈H
- Switching: v_ih − w_ih = u_ih − u_{i,h−1}, ∀ i∈P, h∈H, h > 1
