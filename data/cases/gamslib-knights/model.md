Sets
- I: ordered board row and column indices, ord(i) ∈ {1, …, |I|} (data/board_lines.csv: index)
- N: relative knight moves (data/knight_moves.csv: move)
- M = {(n, i, j, i', j') ∈ N × I^4 : ord(i') = ord(i) + Δh_n, ord(j') = ord(j) + Δv_n}: valid on-board knight jumps (derived)

Parameters
- Δh_n: row ordinal offset of move n (knight_moves.csv: h_offset)
- Δv_n: column ordinal offset of move n (knight_moves.csv: v_offset)

Variables
- x_ij ∈ {0, 1}: 1 if a knight is placed on square (i, j), ∀ i ∈ I, j ∈ I
- total free, continuous: total number of knights placed on the board

Objective
- max total

Constraints
- Total knights: total − Σ_{i∈I} Σ_{j∈I} x_ij = 0
- Pairwise move conflict: x_ij + x_{i'j'} ≤ 1, ∀ (n, i, j, i', j') ∈ M
