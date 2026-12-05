Sets
- I: ordered board row and column indices, ord(i) ∈ {1, …, |I|} (data/board_lines.csv: index)
- S: ordered interior diagonal indices, ord(s) ∈ {1, …, |S|} with |S| = 2|I| − 3 (data/diagonals.csv: diagonal)
- F: pre-assigned queen triples (a, i, j) with a ∈ {white, black}, i, j ∈ I (data/fixed_queens.csv: army, row, col)

Parameters
- sh_s = ord(s) − |I| + 1: shift of interior diagonal s, ∀ s ∈ S (derived)
- D^+_s = {(i, j) ∈ I × I : ord(j) − ord(i) = sh_s}: squares on interior forward diagonal s, ∀ s ∈ S (derived)
- D^-_s = {(i, j) ∈ I × I : ord(i) + ord(j) = |I| + 1 + sh_s}: squares on interior backward diagonal s, ∀ s ∈ S (derived)

Variables
- xw_ij ∈ {0, 1}: 1 if a white queen is placed on square (i, j), ∀ i ∈ I, j ∈ I
- xb_ij ∈ {0, 1}: 1 if a black queen is placed on square (i, j), ∀ i ∈ I, j ∈ I
- wa_i ∈ {0, 1}: 1 if row i is available to white queens (0 if available to black), ∀ i ∈ I
- wb_j ∈ {0, 1}: 1 if column j is available to white queens (0 if available to black), ∀ j ∈ I
- wc_s ∈ {0, 1}: 1 if interior forward diagonal s is available to white queens, ∀ s ∈ S
- wd_s ∈ {0, 1}: 1 if interior backward diagonal s is available to white queens, ∀ s ∈ S
- tot free, continuous: common number of queens in each army

Objective
- max tot

Constraints
- White row allowance: wa_i − xw_ij ≥ 0, ∀ i ∈ I, j ∈ I
- Black row allowance: wa_i + xb_ij ≤ 1, ∀ i ∈ I, j ∈ I
- White column allowance: wb_j − xw_ij ≥ 0, ∀ i ∈ I, j ∈ I
- Black column allowance: wb_j + xb_ij ≤ 1, ∀ i ∈ I, j ∈ I
- White forward diagonal allowance: wc_s − xw_ij ≥ 0, ∀ s ∈ S, (i, j) ∈ D^+_s
- Black forward diagonal allowance: wc_s + xb_ij ≤ 1, ∀ s ∈ S, (i, j) ∈ D^+_s
- White backward diagonal allowance: wd_s − xw_ij ≥ 0, ∀ s ∈ S, (i, j) ∈ D^-_s
- Black backward diagonal allowance: wd_s + xb_ij ≤ 1, ∀ s ∈ S, (i, j) ∈ D^-_s
- White army count: tot − Σ_{i∈I} Σ_{j∈I} xw_ij = 0
- Black army count: tot − Σ_{i∈I} Σ_{j∈I} xb_ij = 0
- Fixed queens: xw_ij = 1 ∀ (white, i, j) ∈ F, and xb_ij = 1 ∀ (black, i, j) ∈ F
