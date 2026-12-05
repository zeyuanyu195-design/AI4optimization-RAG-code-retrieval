Sets
- I: candidate items (data/items.csv: item)
- B: available bins (data/bins.csv: bin)

Parameters
- w_i: weight of item i ∈ I (data/items.csv: weight)
- v_i: value of item i ∈ I (data/items.csv: value)
- C_b: weight capacity of bin b ∈ B (data/bins.csv: capacity)

Variables
- x_{i,b} ∈ {0, 1}: 1 if item i is packed into bin b, ∀ i ∈ I, b ∈ B

Objective
- max Σ_{i∈I} Σ_{b∈B} v_i · x_{i,b}

Constraints
- Single-assignment per item: Σ_{b∈B} x_{i,b} ≤ 1, ∀ i ∈ I
- Bin weight capacity: Σ_{i∈I} w_i · x_{i,b} ≤ C_b, ∀ b ∈ B
