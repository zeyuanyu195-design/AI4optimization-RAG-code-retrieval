Sets
- I: candidate delivery vehicle types (data/vehicles.csv: vehicle)

Parameters
- p_i: unit purchase price of vehicle type i in thousand dollars (data/vehicles.csv: price)
- c_i: daily parcel capacity of vehicle type i in parcels/day (data/vehicles.csv: capacity)
- v_i: top speed of vehicle type i in km/h (data/vehicles.csv: speed)
- B: capital purchase budget in thousand dollars (data/parameters.csv: budget)
- D: required daily parcel delivery demand (data/parameters.csv: parcels)
- w: marketing importance weight on advertised top speed (data/parameters.csv: weight)
- M = max_{i∈I} v_i: tight upper bound on fleet top speed for exact maximum selection

Variables
- buy_i ≥ 0, integer: number of vehicles of type i purchased, ∀ i ∈ I
- in_fleet_i ∈ {0, 1}, binary: 1 if vehicle type i is present in the fleet, ∀ i ∈ I
- select_i ∈ {0, 1}, binary: 1 if vehicle type i is selected as the maximum-speed operand, ∀ i ∈ I
- topspeed ∈ ℝ, continuous: advertised top speed of the purchased fleet

Objective
- max Σ_{i∈I} ((c_i · v_i) / D) · buy_i + w · topspeed

Constraints
- Capital budget limit (spend): Σ_{i∈I} p_i · buy_i ≤ B
- Daily parcel delivery requirement (deliver): Σ_{i∈I} c_i · buy_i ≥ D
- Fleet membership link (is_in_fleet): in_fleet_i − buy_i ≤ 0, ∀ i ∈ I
- Maximum lower bound (max_lb): topspeed − v_i · in_fleet_i ≥ 0, ∀ i ∈ I
- Maximum upper bound on selected type (max_ub): topspeed − v_i · in_fleet_i + M · select_i ≤ M, ∀ i ∈ I
- Unique maximum operand selection (pick_one): Σ_{i∈I} select_i = 1
