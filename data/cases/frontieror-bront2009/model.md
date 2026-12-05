Sets
- `N = {0, ..., n - 1}`: products (`data/instance.json: products`), indexed by `j, h`.
- `M = {0, ..., m - 1}`: flight legs (`network.legs`), indexed by `i`.
- `L = {0, ..., |segments| - 1}`: customer segments (`segments`), indexed by `l`.
- `C_l subseteq N`: consideration set of segment `l` (`pid - 1` for `pid` in `segments[l].consideration_set`).
- `Omega = {S subseteq N : S != empty}`: all `2^n - 1` nonempty offer sets.

Parameters
- `T`: booking horizon length (`booking_horizon.T`); `lambda`: per-period arrival probability (`lambda`).
- `c_i`: seat capacity of leg `i` (`network.legs[i].capacity`, where `leg_id = i + 1`).
- `r_j`: fare of product `j` (`products[j].fare`); `a_{i,j} in {0, 1}`: `1` if `i + 1 in products[j].legs_used`, else `0`.
- `lambda_l`: segment arrival rate (`segments[l].lambda_l`), `p_l = lambda_l / lambda`.
- `v_{l,j}`: preference weight of segment `l` for `j in C_l` (`segments[l].preference_vector`); `v_{l,0} > 0`: no-purchase weight (`segments[l].no_purchase_preference`).
- `P_{l,j}(S) = v_{l,j} / (v_{l,0} + sum_{h in C_l cap S} v_{l,h})` if `j in C_l cap S` else `0`.
- `P_j(S) = sum_{l in L} p_l * P_{l,j}(S)`; `R(S) = sum_{j in S} r_j * P_j(S)`; `Q_i(S) = sum_{j in S} a_{i,j} * P_j(S)`.

Variables
- `t_S >= 0` (continuous): number of booking periods during which nonempty offer set `S in Omega` is offered.

Objective
- Maximize expected booking-horizon revenue:
  `max sum_{S in Omega} lambda * R(S) * t_S`

Constraints
- Flight leg seat capacities:
  `sum_{S in Omega} lambda * Q_i(S) * t_S <= c_i`, for all `i in M`
- Booking horizon time budget:
  `sum_{S in Omega} t_S <= T`
