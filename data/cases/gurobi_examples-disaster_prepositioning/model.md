Sets
- T_inc: disaster types with include = 1 (data/disasterTypeSelection.csv: disasterType, include)
- K = {0, …, m − 1}: historical disaster scenarios (distinct DisasterID values in data/disasters.csv with Type ∈ T_inc, sorted lexicographically)
- I = {0, …, n − 1}: warehouses holding target_item after applying gglAddressAsciiMapFrom → gglAddressAsciiMapTo (data/depotMapping.csv, data/actual.csv: ItemName, gglAddress), sorted lexicographically by canonical gglAddress

Parameters
- x_i: starting inventory of target_item at warehouse i ∈ I, summed over matching rows (data/actual.csv: Total)
- S = Σ_{i∈I} x_i: total national warehouse inventory of target_item
- A_k: total affected population in scenario k ∈ K, summed over scenario rows (data/disasters.csv: TotAffected)
- d_k = min(A_k, S): capped item demand in scenario k, ∀ k ∈ K
- p_k = 1 / m: uniform probability of disaster scenario k, ∀ k ∈ K
- loc*: gglAddress of the first record of scenario k* = reference_disaster_index (data/parameters.csv, data/disasters.csv)
- τ_i: driving time in hours for index i when rows of data/distanceMatrix.csv with depotGglAddressAscii ∈ I and disasterGglAddressAscii = loc* are sorted by depotCity (data/distanceMatrix.csv: drivingTime_hrs)

Variables
- y_{k,i} ≥ 0, continuous: quantity of target_item shipped from warehouse i in disaster scenario k, ∀ k ∈ K, i ∈ I

Objective
- min Σ_{k∈K} p_k · Σ_{i∈I} τ_i · y_{k,i}

Constraints
- Scenario demand satisfaction: Σ_{i∈I} y_{k,i} = d_k, ∀ k ∈ K
- Warehouse stock limit: y_{k,i} ≤ x_i, ∀ k ∈ K, i ∈ I
