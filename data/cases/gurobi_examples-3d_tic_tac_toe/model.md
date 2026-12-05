Sets
- G = {0, …, n − 1}³: cells (i, j, k) of the n × n × n board, where n = board_size (data/parameters.csv)
- L: all straight lines and diagonals l = (c_{l,0}, …, c_{l,n−1}) ⊂ G of length n (axis-parallel lines, slice face diagonals across all three coordinate planes, and the four main space diagonals; |L| = 49 when n = 3)

Parameters
- n: grid side length (data/parameters.csv: board_size)
- K_X: total number of X symbols on the board (data/parameters.csv: num_x)

Variables
- x_{i,j,k} ∈ {0, 1}, binary: 1 if cell (i, j, k) contains X and 0 if it contains O, ∀ (i, j, k) ∈ G
- y_l ∈ {0, 1}, binary: 1 if line l contains n identical symbols (all X or all O), ∀ l ∈ L

Objective
- min Σ_{l∈L} y_l

Constraints
- Symbol count: Σ_{(i,j,k)∈G} x_{i,j,k} = K_X
- Not all O when incomplete: Σ_{c∈l} x_c + y_l ≥ 1, ∀ l ∈ L
- Not all X when incomplete: Σ_{c∈l} x_c − (n − 2) · y_l ≤ n − 1, ∀ l ∈ L
