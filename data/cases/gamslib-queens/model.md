Sets
- I: ordered board rank and file indices with 1-based ordinal ord(i) ∈ {1, …, |I|} (data/board_lines.csv: index)
- S = {1, …, 2|I| − 3}: interior diagonal indices of length at least 2 (derived)

Parameters
- sh_s = s − |I| + 1: diagonal column shift for diagonal s ∈ S (derived)
- rev_i = |I| + 1 − 2 · ord(i): reversal offset for rank i ∈ I (derived)

Variables
- x_{i,j} ∈ {0, 1}: 1 if square (i, j) is occupied by a queen, 0 otherwise, ∀ i ∈ I, j ∈ I

Objective
- max Σ_{i∈I} Σ_{j∈I} x_{i,j}

Constraints
- One queen per rank: Σ_{j∈I} x_{i,j} = 1, ∀ i ∈ I
- One queen per file: Σ_{i∈I} x_{i,j} = 1, ∀ j ∈ I
- Forward diagonal conflict: Σ_{(i,j)∈I×I : ord(j) = ord(i) + sh_s} x_{i,j} ≤ 1, ∀ s ∈ S
- Backward diagonal conflict: Σ_{(i,j)∈I×I : ord(j) = ord(i) + rev_i + sh_s} x_{i,j} ≤ 1, ∀ s ∈ S
