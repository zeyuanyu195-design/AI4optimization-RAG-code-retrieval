Sets
- C: counties (data/counties.csv: county)
- E: existing healthcare facilities (data/existing_facilities.csv: facility)
- T: candidate temporary healthcare facility sites (data/temporary_facilities.csv: facility)
- F = E ∪ T: all healthcare facility locations

Parameters
- (X_c, Y_c): centroid coordinates of county c in tens of miles (counties.csv: x_coord, y_coord)
- Dem_c: patient treatment demand of county c (counties.csv: demand)
- (X_f, Y_f): coordinates of facility f ∈ F in tens of miles (existing_facilities.csv, temporary_facilities.csv: x_coord, y_coord)
- Cap_f: patient capacity of facility f ∈ F (existing_facilities.csv, temporary_facilities.csv: capacity)
- Dist_{c,f} = √((X_c − X_f)² + (Y_c − Y_f)²): Euclidean distance between county c and facility f in tens of miles
- dCost: driving cost per patient per 10 miles (parameters.csv: driving_cost_per_10_miles)
- tFCost: fixed cost of building a temporary facility (parameters.csv: temp_facility_cost)
- M: penalty per unit of extra capacity added at a temporary site (parameters.csv: extra_capacity_penalty)

Variables
- y_t ∈ {0, 1}: 1 if a temporary facility is built at site t, ∀ t ∈ T
- x_{c,f} ≥ 0, continuous: number of patients from county c assigned to facility f, ∀ c ∈ C, f ∈ F
- z_t ≥ 0, continuous: extra patient capacity added at temporary site t, ∀ t ∈ T

Objective
- min Σ_{c∈C} Σ_{f∈F} dCost · Dist_{c,f} · x_{c,f} + Σ_{t∈T} tFCost · y_t + Σ_{t∈T} M · z_t

Constraints
- County demand satisfaction: Σ_{f∈F} x_{c,f} = Dem_c, ∀ c ∈ C
- Existing facility capacity: Σ_{c∈C} x_{c,e} ≤ Cap_e, ∀ e ∈ E
- Temporary facility capacity: Σ_{c∈C} x_{c,t} − Cap_t · y_t − z_t ≤ 0, ∀ t ∈ T
