Sets
- H: hubs (data/hubs.csv: hub); S: spokes (data/spokes.csv: spoke); T: truck types (data/truck_types.csv: truck_type)
- R ⊆ S × H: spoke-hub routes (data/routes.csv: spoke, hub)
- P = {(o, h, d) ∈ S × H × S : (o, h) ∈ R, (d, h) ∈ R, o ≠ d}: transshipment triples
- D ⊆ S × S: origin-destination shipments (data/shipments.csv: origin, destination)

Parameters
- M_trk, M_vol: route truck cap and triple volume cap (data/parameters.csv: max_trucks, max_volume)
- dep_s, arr_s: earliest departure and latest return minutes at spoke s (spokes.csv: min_dep_time, max_arr_time)
- Q_t, c_t, v_t: capacity, cost per mile, and mph of truck type t (truck_types.csv: capacity, cost_per_mile, miles_per_hour)
- l_ht: hub handling time in minutes (load_times.csv: load_time); d_sh: route distance in miles (routes.csv: distance)
- V_od: shipment demand (shipments.csv: total_volume)
- E_sht = ⌈l_ht + dep_s + 60·d_sh / v_t⌉, L_sht = ⌊arr_s − l_ht − 60·d_sh / v_t⌋, π_sht = 1 if E_sht < L_sht else 0

Variables
- n_sht ∈ {0, …, M_trk}, integer: round-trip trucks of type t on route (s, h) ∈ R, ∀ t ∈ T
- fin_ohdt ∈ {0, …, M_vol}, integer: inbound volume on triple (o, h, d) ∈ P on truck type t ∈ T
- fout_ohdt ∈ {0, …, M_vol}, integer: outbound volume on triple (o, h, d) ∈ P on truck type t ∈ T

Objective
- min Σ_{(s,h)∈R} Σ_{t∈T} 2 · d_sh · c_t · n_sht

Constraints
- Route feasibility: n_sht ≤ π_sht · M_trk, ∀ (s, h) ∈ R, t ∈ T
- Inbound capacity: Σ_{d:(s,h,d)∈P} fin_shdt − Q_t · n_sht ≤ 0, ∀ (s, h) ∈ R, t ∈ T
- Hub flow balance: Σ_{t∈T} fin_ohdt − Σ_{t∈T} fout_ohdt = 0, ∀ (o, h, d) ∈ P
- Shipment demand: Σ_{h:(o,h,d)∈P} Σ_{t∈T} fin_ohdt = V_od, ∀ (o, d) ∈ D
- Hub volume availability: Σ_{o:(o,h,s)∈P} Σ_{t1∈T: E_oht1 ≤ L_sht} fin_ohst1 − Σ_{o:(o,h,s)∈P} Σ_{t2∈T: L_oht2 ≤ L_sht} fout_ohst2 ≥ 0, ∀ (s, h) ∈ R, t ∈ T
