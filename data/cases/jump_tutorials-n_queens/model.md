Sets
- I = {1, …, N}: board rows and columns (N from data/parameters.csv: board_size)
- K = {−(N − 1), …, N − 1}: diagonal and anti-diagonal offsets (derived from N)

Parameters
- N: side length of the square chessboard (data/parameters.csv: board_size)

Variables
- x_{r,c} ∈ {0,1}: 1 if a queen is placed on row r and column c, 0 otherwise, ∀ r ∈ I, c ∈ I

Objective
- min 0 (pure feasibility problem)

Constraints
- Row exclusivity: Σ_{c∈I} x_{r,c} = 1, ∀ r ∈ I
- Column exclusivity: Σ_{r∈I} x_{r,c} = 1, ∀ c ∈ I
- Main diagonals: Σ_{r∈I, c∈I : c − r = k} x_{r,c} ≤ 1, ∀ k ∈ K
- Anti-diagonals: Σ_{r∈I, c∈I : r + c − (N + 1) = k} x_{r,c} ≤ 1, ∀ k ∈ K
