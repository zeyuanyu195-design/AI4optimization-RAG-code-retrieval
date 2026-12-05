Sets
- I: bike-share stations (data/top_stations.csv: station)
- T = {t_0, …, t_end}: rush-hour integers from start_hour to end_hour on target_date (data/parameters.csv, data/stations_flow.csv: datetime); T_+ = T ∖ {t_0}

Parameters
- c_i: dock capacity of station i (data/top_stations.csv: capacity)
- s_{i,t}: forecast trip departures at station i in hour t on target_date (data/stations_flow.csv: start_forecast)
- e_{i,t}: forecast trip arrivals at station i in hour t on target_date (data/stations_flow.csv: end_forecast)
- N: hourly reserve bikes available to add across all stations (data/parameters.csv: num_bikes)
- M: transfer activation big-M constant (data/parameters.csv: transfer_big_m)
- L_{i,t} = max(0, s_{i,t−1} − e_{i,t−1}): tight magnitude bound for negative net balance a_{i,t}, ∀ i ∈ I, t ∈ T_+

Variables
- y_{i,t}, z_{i,t}, q_{i,t}, l_{i,t} ≥ 0, continuous: bikes added, bikes removed, beginning inventory, and lost sales at station i in hour t, ∀ i ∈ I, t ∈ T
- a_{i,t} ∈ ℝ, continuous: net prior-hour bike balance before truncation at zero, ∀ i ∈ I, t ∈ T_+
- u_{i,t} ∈ {0, 1}, binary: positive-balance indicator linearizing q_{i,t} = max(0, a_{i,t}), ∀ i ∈ I, t ∈ T_+
- x_{i,t}, w_{i,t} ∈ {0, 1}, binary: 1 if bikes are added to or removed from station i in hour t, ∀ i ∈ I, t ∈ T

Objective
- min Σ_{i∈I} Σ_{t∈T} (l_{i,t} + x_{i,t} + w_{i,t})

Constraints
- Addition and removal bounds: y_{i,t} ≤ c_i, z_{i,t} ≥ e_{i,t} − s_{i,t} − c_i, and z_{i,t} ≤ max(0, e_{i,t} − s_{i,t}), ∀ i ∈ I, t ∈ T
- Initial inventory: q_{i,t_0} = 0, ∀ i ∈ I
- Prior-hour net balance: a_{i,t} − y_{i,t−1} − q_{i,t−1} + z_{i,t−1} = e_{i,t−1} − s_{i,t−1}, ∀ i ∈ I, t ∈ T_+
- Nonnegative inventory transition (q_{i,t} = max(0, a_{i,t})): q_{i,t} − a_{i,t} ≥ 0, q_{i,t} − c_i · u_{i,t} ≤ 0, and q_{i,t} − a_{i,t} + L_{i,t} · u_{i,t} ≤ L_{i,t}, ∀ i ∈ I, t ∈ T_+
- Inventory capacity: q_{i,t} ≤ c_i, ∀ i ∈ I, t ∈ T
- Lost sales: l_{i,t} − z_{i,t} + y_{i,t} + q_{i,t} ≥ s_{i,t} − e_{i,t}, ∀ i ∈ I, t ∈ T
- Hourly reserve limit: Σ_{i∈I} y_{i,t} ≤ N, ∀ t ∈ T
- Transfer triggers: y_{i,t} − M · x_{i,t} ≤ 0 and z_{i,t} − M · w_{i,t} ≤ 0, ∀ i ∈ I, t ∈ T
