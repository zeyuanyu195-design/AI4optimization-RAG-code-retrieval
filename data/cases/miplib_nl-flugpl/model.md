Sets
- T: ordered planning periods t in {1, ..., |T|} (data/periods.csv: period)

Parameters
- B_1: initial standard aircraft balance in period 1 (data/periods.csv: aircraft_balance at t = 1)
- D_t: minimum required flight hours in period t (data/periods.csv: min_flight_hours)
- c_S, c_A, c_U: unit costs per standard aircraft, per newly acquired aircraft, and per overtime hour (data/parameters.csv: standard_aircraft_cost, rental_aircraft_cost, overtime_cost)
- h_S, h_A: flight hours provided per standard aircraft and training hours consumed per newly acquired aircraft (data/parameters.csv: standard_aircraft_hours, rental_aircraft_hours)
- A_max: maximum newly acquired aircraft per period (data/parameters.csv: max_rental_aircraft)
- rho: period-to-period standard aircraft retention rate (data/parameters.csv: aircraft_retention_rate)
- S_min, S_max: lower and upper bounds on standard aircraft for periods t >= 2 (data/parameters.csv: min_standard_aircraft_period_2_6, max_standard_aircraft_period_2_6)
- u_max = 20: maximum overtime hours per active standard aircraft per period

Variables
- S_1 >= 0, continuous: active standard aircraft in period 1
- S_t in [S_min, S_max], integer: active standard aircraft in period t, for all t in T \ {1}
- A_t in [0, A_max], integer: newly acquired aircraft in period t, for all t in T
- U_t >= 0, continuous: overtime flight hours used in period t, for all t in T

Objective
- min sum_{t in T} (c_S * S_t + c_A * A_t + c_U * U_t)

Constraints
- Initial fleet: S_1 = B_1
- Fleet transition: rho * S_{t-1} + A_{t-1} - S_t = 0, for all t in T \ {1}
- Flight-hour requirement: h_S * S_t - h_A * A_t + U_t >= D_t, for all t in T
- Overtime limit: U_t - u_max * S_t <= 0, for all t in T
