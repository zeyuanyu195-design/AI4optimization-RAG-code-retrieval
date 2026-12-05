Sets
- I: candidate products (data/products.csv: product)
- S ⊆ I × I: product pairs with nonzero synergy or cannibalization effect (data/synergies.csv: product_i, product_j)

Parameters
- c_i: development cost of product i in millions of dollars (data/products.csv: cost)
- p_i: standalone profit of product i in millions of dollars (data/products.csv: profit)
- s_{i,j}: extra profit (positive synergy or negative cannibalization) in millions of dollars if both products i and j are launched, ∀ (i, j) ∈ S (data/synergies.csv: synergy)
- B: total development budget in millions of dollars (data/parameters.csv: budget)

Variables
- x_i ∈ {0, 1}, binary: 1 if product i is launched, ∀ i ∈ I
- y_{i,j} ∈ {0, 1}, binary: logical AND indicator equal to 1 iff both x_i = 1 and x_j = 1, ∀ i ∈ I, j ∈ I

Objective
- max Σ_{i∈I} p_i · x_i + Σ_{(i,j)∈S} s_{i,j} · y_{i,j}

Constraints
- Development budget: Σ_{i∈I} c_i · x_i ≤ B
- Logical AND upper bound (first product): y_{i,j} ≤ x_i, ∀ i ∈ I, j ∈ I
- Logical AND upper bound (second product): y_{i,j} ≤ x_j, ∀ i ∈ I, j ∈ I
- Logical AND lower bound (co-launch): y_{i,j} ≥ x_i + x_j − 1, ∀ i ∈ I, j ∈ I
