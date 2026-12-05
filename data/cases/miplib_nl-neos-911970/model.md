Sets
- `I = {1, ..., N1}`: employees `i` (`data/parameters.csv`: `N1`, columns `Emp1..EmpN1` in `C1.csv` and `C2.csv`)
- `J = {1, ..., N2}`: shift patterns `j` (`data/parameters.csv`: `N2`, `ShiftID` in `C1.csv`–`C3.csv`)

Parameters
- `w_{j,i}`: workload contributed by employee `i` when assigned to shift pattern `j` (`data/C1.csv`)
- `c_{j,i}`: labor cost incurred by employee `i` when assigned to shift pattern `j` (`data/C2.csv`)
- `W_j^{max}`: soft maximum total workload ceiling for shift pattern `j` (`data/C3.csv`: `MaxWorkload`)
- `C_j^{max}`: soft maximum total labor cost ceiling for shift pattern `j` (`data/C3.csv`: `MaxCost`)

Variables
- `x_{i,j} in {0, 1}`: binary variable equal to 1 if employee `i` is assigned to shift pattern `j`, for all `i in I, j in J`
- `s_j^w >= 0, continuous`: excess workload above `W_j^{max}` on shift pattern `j`, for all `j in J`
- `s_j^c >= 0, continuous`: excess labor cost above `C_j^{max}` on shift pattern `j`, for all `j in J`

Objective
- Minimize total excess workload and excess labor cost across all shift patterns:
  `min sum_{j in J} (s_j^w + s_j^c)`

Constraints
- Single shift per employee: `sum_{j in J} x_{i,j} = 1`, for all `i in I`
- Minimum shift coverage: `sum_{i in I} x_{i,j} >= 1`, for all `j in J`
- Soft workload ceiling: `sum_{i in I} w_{j,i} * x_{i,j} - s_j^w <= W_j^{max}`, for all `j in J`
- Soft labor cost ceiling: `sum_{i in I} c_{j,i} * x_{i,j} - s_j^c <= C_j^{max}`, for all `j in J`
