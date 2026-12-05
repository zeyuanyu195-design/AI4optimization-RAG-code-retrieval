Sets
- I: knapsack resource dimensions (data/dimensions.csv: dimension)
- J: candidate items (data/items.csv: item)

Parameters
- v_j: value of item j, for j in J (data/items.csv: value)
- b_i: capacity of knapsack along dimension i, for i in I (data/dimensions.csv: capacity)
- a_{i,j}: weight consumed by item j on dimension i, for i in I, j in J (data/weights.csv: weight)

Variables
- x_j in {0, 1}: 1 if item j is selected, 0 otherwise, for all j in J

Objective
- max sum_{j in J} v_j * x_j

Constraints
- Dimension capacity: sum_{j in J} a_{i,j} * x_j <= b_i, for all i in I
