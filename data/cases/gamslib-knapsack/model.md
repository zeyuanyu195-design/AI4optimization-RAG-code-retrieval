Sets
- I: candidate items (data/items.csv: item)

Parameters
- p_i: utility (profit) of item i (data/items.csv: profit)
- w_i: weight of item i (data/items.csv: weight)
- c: maximum weight capacity of the knapsack (data/parameters.csv: capacity)

Variables
- x_i ∈ {0, 1}: 1 if item i is selected for the knapsack, 0 otherwise, ∀ i ∈ I

Objective
- max Σ_{i∈I} p_i · x_i

Constraints
- Knapsack weight capacity: Σ_{i∈I} w_i · x_i ≤ c
