Sets
- I = {1, …, N}: digit values, row indices, and column indices (N from data/parameters.csv: grid_size)
- B = {0, …, N/S − 1} × {0, …, N/S − 1}: sub-box block coordinates (p, q), where box (p, q) covers rows {S·p + 1, …, S·(p + 1)} and columns {S·q + 1, …, S·(q + 1)} (S from data/parameters.csv: box_size)
- C ⊆ I × I × I: pre-assigned clue triples (v, r, c) (data/clues.csv: value, row, col)

Parameters
- N: grid dimension and number of distinct digits (data/parameters.csv: grid_size)
- S: side length of each square sub-box (data/parameters.csv: box_size)

Variables
- x_{v,r,c} ∈ {0, 1}, binary: 1 if value v is placed in row r and column c, 0 otherwise, ∀ v ∈ I, r ∈ I, c ∈ I

Objective
- min 0 (pure feasibility problem)

Constraints
- One digit per cell: Σ_{v∈I} x_{v,r,c} = 1, ∀ r ∈ I, c ∈ I
- Row uniqueness: Σ_{c∈I} x_{v,r,c} = 1, ∀ v ∈ I, r ∈ I
- Column uniqueness: Σ_{r∈I} x_{v,r,c} = 1, ∀ v ∈ I, c ∈ I
- Box uniqueness: Σ_{k=1}^{S} Σ_{m=1}^{S} x_{v, S·p+k, S·q+m} = 1, ∀ v ∈ I, (p, q) ∈ B
- Starting clues: x_{v,r,c} = 1, ∀ (v, r, c) ∈ C
