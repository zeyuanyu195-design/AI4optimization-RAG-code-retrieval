Sets
- A: ordered amino acid positions k ∈ A (data/amino_acids.csv: position)
- H = {i ∈ A : is_hydrophobic_i = 1}: hydrophobic amino acid positions (data/amino_acids.csv: is_hydrophobic)
- P = {(i, j) ∈ H × H : j > i + 1}: non-contiguous hydrophobic pairs
- T_2 = {(i, j, k) : (i, j) ∈ P, k ∈ A, i ≤ k < j, 2k = i + j − 1}: valid midpoint-fold triples
- T_1 = {(i, j, k) : (i, j) ∈ P, k ∈ A, i ≤ k < j, 2k ≠ i + j − 1}: forbidden intermediate-fold triples
- P_fold = {(i, j) : ∃ k with (i, j, k) ∈ T_2}: hydrophobic pairs separated by an even number of intermediate acids

Parameters
- h_k ∈ {0, 1}: hydrophobicity indicator at chain position k (data/amino_acids.csv: is_hydrophobic)

Variables
- x_{i,j} ∈ {0, 1}, binary: 1 if hydrophobic acids i and j are matched, ∀ (i, j) ∈ P
- y_k ∈ {0, 1}, binary: 1 if a fold occurs between position k and k + 1, ∀ k ∈ A

Objective
- max Σ_{(i,j)∈P_fold} x_{i,j}

Constraints
- No intermediate folds: y_k + x_{i,j} ≤ 1, ∀ (i, j, k) ∈ T_1
- Required midpoint fold: x_{i,j} − y_k ≤ 0, ∀ (i, j, k) ∈ T_2
