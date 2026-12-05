Sets
- I: items to be packed (data/items.csv: item)
- J = \{0, 1, \dots, U - 1\}: candidate bins, where U is the First-Fit Decreasing (FFD) upper bound on the required number of bins computed from s_i and B

Parameters
- s_i: width/size of item i, \forall i \in I (data/items.csv: size)
- B: capacity of each bin (data/parameters.csv: bin_capacity)
- U: number of bins used by sorting items in nonincreasing order of s_i and greedily placing each item into the first open bin with residual capacity \ge s_i (opening a new bin of capacity B otherwise)

Variables
- x_{ij} \in \{0, 1\}, binary: 1 if item i is packed into bin j, \forall i \in I,\; j \in J
- y_j \in \{0, 1\}, binary: 1 if bin j is used, \forall j \in J

Objective
- \min \sum_{j \in J} y_j

Constraints
- Item assignment: \sum_{j \in J} x_{ij} = 1, \forall i \in I
- Bin capacity: \sum_{i \in I} s_i \cdot x_{ij} \le B \cdot y_j, \forall j \in J
- Tightened linking: x_{ij} \le y_j, \forall i \in I,\; j \in J
- Symmetry-breaking bin ordering: y_j \ge y_{j+1}, \forall j \in \{0, \dots, U - 2\}
