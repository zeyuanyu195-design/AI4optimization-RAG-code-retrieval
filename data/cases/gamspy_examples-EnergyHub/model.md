Sets
- T: operating hours (data/hourly_data.csv: hour)

Parameters
- Dh_t: heating demand in hour t (data/hourly_data.csv: Dh)
- De_t: electrical demand in hour t (data/hourly_data.csv: De)
- Dc_t: cooling demand in hour t (data/hourly_data.csv: Dc)
- λ_t: grid electricity price in hour t (data/hourly_data.csv: lamda)
- CBmax: upper bound on thermal input to the absorption chiller (data/parameters.csv: CBmax)
- η_ee: transformer electricity conversion efficiency (data/parameters.csv: eta_ee)
- η_ghf: gas furnace gas-to-heat conversion efficiency (data/parameters.csv: eta_ghf)
- η_hc: absorption chiller heat-to-cooling conversion efficiency (data/parameters.csv: eta_hc)
- c_g: unit natural gas price (data/parameters.csv: gas_price)

Variables
- E_t ≥ 0, continuous: grid electricity imported in hour t, ∀ t ∈ T
- G_t ≥ 0, continuous: natural gas consumed by the furnace in hour t, ∀ t ∈ T
- H1_t ≥ 0, continuous: furnace thermal output routed directly to heating load in hour t, ∀ t ∈ T
- 0 ≤ H2_t ≤ CBmax, continuous: furnace thermal output routed to the absorption chiller in hour t, ∀ t ∈ T

Objective
- min Σ_{t∈T} (λ_t · E_t + c_g · G_t)

Constraints
- Electrical load balance (eq2): η_ee · E_t = De_t, ∀ t ∈ T
- Direct heating load balance (eq3): H1_t = Dh_t, ∀ t ∈ T
- Furnace thermal split balance (eq4): η_ghf · G_t − H1_t − H2_t = 0, ∀ t ∈ T
- Cooling load balance (eq5): η_hc · H2_t = Dc_t, ∀ t ∈ T
