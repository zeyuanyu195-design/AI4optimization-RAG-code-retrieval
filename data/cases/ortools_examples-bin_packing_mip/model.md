Sets
- I: items to pack (data/items.csv: item)
- B: candidate bins (data/bins.csv: bin)

Parameters
- w_i: weight of item i ∈ I (data/items.csv: weight)
- C: weight capacity of each bin (data/parameters.csv: bin_capacity)

Variables
- x_{i,j} ∈ {0, 1}: 1 if item i is packed in candidate bin j, ∀ i ∈ I, j ∈ B
- y_j ∈ {0, 1}: 1 if candidate bin j is used, ∀ j ∈ B

Objective
- min Σ_{j∈B} y_j

Constraints
- Item assignment: Σ_{j∈B} x_{i,j} = 1, ∀ i ∈ I
- Bin capacity and activation: Σ_{i∈I} w_i · x_{i,j} - C · y_j ≤ 0, ∀ j ∈ B
