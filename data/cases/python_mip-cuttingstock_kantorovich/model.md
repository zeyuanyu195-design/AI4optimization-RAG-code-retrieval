Sets
- I: requested item types (data/items.csv: item)
- J = {0, 1, …, n − 1}: candidate stock bars, where n is `max_bars` (data/parameters.csv: max_bars)

Parameters
- w_i, b_i: piece length and required demand of item i ∈ I (data/items.csv: size, demand)
- L: standard length of each raw stock bar (data/parameters.csv: bar_length)
- n: maximum number of available stock bars (data/parameters.csv: max_bars)

Variables
- x_{i,j} ≥ 0, integer: number of pieces of item i ∈ I cut from stock bar j ∈ J, ∀ i ∈ I, j ∈ J
- y_j ∈ {0, 1}, binary: 1 if stock bar j ∈ J is used, 0 otherwise, ∀ j ∈ J

Objective
- min Σ_{j∈J} y_j

Constraints
- Item demand fulfillment: Σ_{j∈J} x_{i,j} ≥ b_i, ∀ i ∈ I
- Bar length capacity: Σ_{i∈I} w_i · x_{i,j} − L · y_j ≤ 0, ∀ j ∈ J
- Symmetry-breaking bar usage order: y_{j−1} − y_j ≥ 0, ∀ j ∈ J ∖ {0}
