Sets
- I: pure-grape wine varieties (data/grapes.csv: grape)
- J: commercial wine blends (data/blends.csv: blend)

Parameters
- inv_i: available stock of pure-grape wine i (data/grapes.csv: inventory)
- prof_j: unit profit from producing wine blend j (data/blends.csv: profit)
- use_{i,j}: units of pure-grape wine i required per unit of wine blend j (data/grape_usage.csv: usage)

Variables
- x_j >= 0, continuous: production quantity of wine blend j, for all j in J

Objective
- max sum_{j in J} prof_j * x_j

Constraints
- Grape inventory limit: sum_{j in J} use_{i,j} * x_j <= inv_i, for all i in I
