Sets
- O_0: filtered incident IDs in OHCAs.csv with start_date ≤ ReceivedTime ≤ end_date (parameters.csv: start_date, end_date)
- B_0: selected station IDs (selected_stations.csv: ID_Base), mapped to base names j = Street ∥ " " ∥ Type (BaseStations.csv)
- I: unique Incident_Location values among O_0; J: unique base names among B_0; P ⊆ I × J: deduplicated (i, j) pairs from Base_to_OHCA_distance.csv restricted to B_0 × O_0

Parameters
- N_i: number of filtered incidents in O_0 at location i ∈ I (OHCAs.csv: Incident_Location)
- D: observation horizon in days (parameters.csv: n_days); λ_i = round(N_i / (24 · D), 6), ∀ i ∈ I; L = Σ_{i∈I} λ_i
- p: maximum number of drone bases to open (parameters.csv: n_drones)
- v: drone speed in km/h (parameters.csv: speed_kmh); m = maintenance_minutes / 60 in hours (parameters.csv: maintenance_minutes)
- d_{i,j}: Haversine distance in meters between location i and base j (Base_to_OHCA_distance.csv: Harversine Distance (meters))
- s_{i,j} = m + 2 · 0.001 · d_{i,j} / v: round-trip service plus maintenance time in hours, ∀ (i, j) ∈ P
- V̄ = 2 · Σ_{(i,j)∈P} s_{i,j}: upper bound for McCormick linearization

Variables
- x_j ∈ {0, 1}: 1 if drone base j is opened, ∀ j ∈ J
- y_{i,j} ∈ {0, 1}: 1 if incident location i is assigned to base j, ∀ (i, j) ∈ P
- 0 ≤ V_j ≤ V̄, continuous: expected queueing factor at base j, ∀ j ∈ J
- ν_{i,j} ≥ 0, continuous: McCormick product V_j · y_{i,j}, ∀ (i, j) ∈ P

Objective
- min (1 / L) · Σ_{(i,j)∈P} (0.5 · λ_i · ν_{i,j} + (λ_i · d_{i,j} / v) · y_{i,j})

Constraints
- Base opening link: y_{i,j} − x_j ≤ 0, ∀ (i, j) ∈ P
- Drone fleet limit: Σ_{j∈J} x_j ≤ p
- Single assignment: Σ_{j:(i,j)∈P} y_{i,j} = 1, ∀ i ∈ I
- Queue stability: Σ_{i:(i,j)∈P} λ_i · s_{i,j} · y_{i,j} ≤ 1, ∀ j ∈ J
- Queue delay identity: V_j − Σ_{i:(i,j)∈P} λ_i · s_{i,j}² · y_{i,j} − Σ_{i:(i,j)∈P} λ_i · s_{i,j} · ν_{i,j} = 0, ∀ j ∈ J
- McCormick envelopes: ν_{i,j} − V_j ≤ 0, ν_{i,j} − V̄ · y_{i,j} ≤ 0, and ν_{i,j} − V_j − V̄ · y_{i,j} ≥ −V̄, ∀ (i, j) ∈ P
