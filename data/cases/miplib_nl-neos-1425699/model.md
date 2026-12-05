Sets
- `I`: upstream manufacturing plants `i` (`data/facility_production.csv`, column 1)
- `J`: candidate distribution centers `j` (`data/cost1.csv`, column 1)
- `K`: downstream customers `k` (`data/q.csv`, column 1)

Parameters
- `Cap_i`: maximum production capacity of plant `i` (`data/facility_production.csv`, column 2)
- `F_j`: fixed setup cost of opening distribution center `j` (`data/cost1.csv`, column 2)
- `C1_{i,j}`: unit transportation cost from plant `i` to distribution center `j` (`data/cost2.csv`)
- `C2_{j,k}`: unit transportation cost from distribution center `j` to customer `k` (`data/cost3.csv`)
- `Dem_k`: minimum demand requirement of customer `k` (`data/q.csv`, column 2)
- `N3`: exact number of distribution centers to open (`data/parameters.csv`: `N3`)
- `M = sum_{i in I} Cap_i`: aggregate plant capacity upper bound for linking inflow to hub opening

Variables
- `y_j in {0, 1}`: binary variable equal to 1 if distribution center `j` is opened, for all `j in J`
- `x_{i,j} >= 0, integer`: shipment quantity from plant `i` to distribution center `j`, for all `i in I, j in J`
- `z_{j,k} >= 0, integer`: shipment quantity from distribution center `j` to customer `k`, for all `j in J, k in K`

Objective
- Minimize total hub opening and two-tier transportation cost:
  `min sum_{j in J} F_j * y_j + sum_{i in I} sum_{j in J} C1_{i,j} * x_{i,j} + sum_{j in J} sum_{k in K} C2_{j,k} * z_{j,k}`

Constraints
- Plant production capacity: `sum_{j in J} x_{i,j} <= Cap_i`, for all `i in I`
- Customer demand satisfaction: `sum_{j in J} z_{j,k} >= Dem_k`, for all `k in K`
- Hub flow conservation: `sum_{i in I} x_{i,j} - sum_{k in K} z_{j,k} = 0`, for all `j in J`
- Hub activation linking (Big-M): `sum_{i in I} x_{i,j} - M * y_j <= 0`, for all `j in J`
- Exact hub count: `sum_{j in J} y_j = N3`
