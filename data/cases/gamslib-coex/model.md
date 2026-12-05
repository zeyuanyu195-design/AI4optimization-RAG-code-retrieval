Sets
- I: ordered board row and column indices, with 1-based ordinal ord(i) ∈ {1, …, |I|} (data/board_indices.csv: index)
- M = {(i, j, i', j') ∈ I^4 : ord(i) = ord(i') ∨ ord(j) = ord(j') ∨ |ord(i) − ord(i')| = |ord(j) − ord(j')|}: pairs of squares (i, j) and (i', j') sharing a row, column, or diagonal (derived from I)

Parameters
- None beyond the derived conflict relation M on ordered set I

Variables
- b_{i,j} ∈ {0, 1}, binary: 1 if square (i, j) is occupied by a black queen, ∀ i ∈ I, j ∈ I
- w_{i,j} ∈ {0, 1}, binary: 1 if square (i, j) is occupied by a white queen, ∀ i ∈ I, j ∈ I
- tot ∈ ℝ, continuous: common number of queens in each army

Objective
- max tot

Constraints
- Peaceful coexistence: b_{i,j} + w_{i',j'} ≤ 1, ∀ (i, j, i', j') ∈ M
- Black army total: tot − Σ_{i∈I} Σ_{j∈I} b_{i,j} = 0
- White army total: tot − Σ_{i∈I} Σ_{j∈I} w_{i,j} = 0
