Sets
- I = {1, …, N}: grid rows, columns, and candidate digits (N from data/parameters.csv: grid_size)
- B = {1, 1 + S, …, N − S + 1}: top-left row/column indices of the square sub-grids (S from data/parameters.csv: subgrid_size)
- G = {(i, j, g_{i,j}) : g_{i,j} > 0}: pre-filled clue cells and their fixed digits (data/grid.csv: row, col, given_digit)

Parameters
- N: grid dimension and maximum digit (data/parameters.csv: grid_size)
- S: side length of each square sub-grid (data/parameters.csv: subgrid_size)
- g_{i,j}: initial digit at row i, column j, with 0 indicating an empty cell (data/grid.csv: given_digit)

Variables
- x_{i,j,k} ∈ {0,1}: 1 if cell (i, j) is assigned digit k, 0 otherwise, ∀ i ∈ I, j ∈ I, k ∈ I

Objective
- min 0 (pure feasibility problem)

Constraints
- One digit per cell: Σ_{k∈I} x_{i,j,k} = 1, ∀ i ∈ I, j ∈ I
- Row uniqueness: Σ_{j∈I} x_{i,j,k} = 1, ∀ i ∈ I, k ∈ I
- Column uniqueness: Σ_{i∈I} x_{i,j,k} = 1, ∀ j ∈ I, k ∈ I
- Sub-grid uniqueness: Σ_{r=a}^{a+S−1} Σ_{c=b}^{b+S−1} x_{r,c,k} = 1, ∀ a ∈ B, b ∈ B, k ∈ I
- Given clues: x_{i,j,k} = 1, ∀ (i, j, k) ∈ G
