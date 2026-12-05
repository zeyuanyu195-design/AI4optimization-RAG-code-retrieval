Sets
- `I`: project sub-tasks `i` (`data/C2.csv`: `Task_ID`)
- `J`: available subcontractors `j` (`data/C1.csv`: `Subcontractor_ID`, matching columns `1..N2` in `C2.csv`–`C4.csv`)
- `K`: project zones `k` (`data/C5.csv`: `Zone_ID`), each defining contiguous task subset `Z_k = {i in I : s_k <= i <= e_k}`

Parameters
- `Y`: benchmark total potential project value (`data/parameters.csv`: `Y`)
- `Cap_j`: maximum global resource capacity of subcontractor `j` (`data/C1.csv`: `Capacity`)
- `P_{i,j}`: profit earned when task `i` is assigned to subcontractor `j` (`data/C2.csv`)
- `G_{i,j}`: global resource consumed by subcontractor `j` when performing task `i` (`data/C3.csv`)
- `L_{i,j}`: local zone resource consumed when task `i` is performed by subcontractor `j` (`data/C4.csv`)
- `s_k, e_k`: start and end task IDs defining zone `k` (`data/C5.csv`: `Start_Task_ID, End_Task_ID`)
- `Lim_k`: maximum local resource limit in zone `k` (`data/C5.csv`: `Local_Resource_Limit`)

Variables
- `x_{i,j} in {0, 1}`: binary decision equal to 1 if task `i` is assigned to subcontractor `j`, for all `i in I, j in J`
- `U >= 0, continuous`: unrealized project profit (opportunity cost relative to `Y`)

Objective
- Minimize unrealized project profit:
  `min U`

Constraints
- Unrealized profit accounting: `U + sum_{i in I} sum_{j in J} P_{i,j} * x_{i,j} = Y`
- Single-subcontractor task assignment: `sum_{j in J} x_{i,j} <= 1`, for all `i in I`
- Global subcontractor resource capacity: `sum_{i in I} G_{i,j} * x_{i,j} <= Cap_j`, for all `j in J`
- Local zone resource limit: `sum_{i in Z_k} sum_{j in J} L_{i,j} * x_{i,j} <= Lim_k`, for all `k in K` with `Z_k != empty`
