Sets
- R: ordered rectangles (data/rectangles.csv: rectangle)
- P = {(i,j) ∈ R × R : i < j}: ordered pairs of distinct rectangles
- D = {LeftOf, RightOf, Above, Below}: pairwise non-overlap separation directions

Parameters
- H_i > 0: vertical height of rectangle i (data/rectangles.csv: height), ∀ i ∈ R
- L_i > 0: horizontal length of rectangle i (data/rectangles.csv: length), ∀ i ∈ R
- W > 0: fixed vertical width of the strip (data/parameters.csv: strip_width)
- U > 0: upper bound on horizontal strip length (data/parameters.csv: length_ub)

Variables
- Lt ≥ 0, continuous: total horizontal length of the strip required
- 0 ≤ x_i ≤ U − L_i, continuous: horizontal left-edge coordinate of rectangle i, ∀ i ∈ R
- H_i ≤ y_i ≤ W, continuous: vertical top-edge coordinate of rectangle i, ∀ i ∈ R
- z_{i,j,d} ∈ {0,1}, binary: 1 if separation relation d ∈ D holds for rectangle pair (i,j), ∀ (i,j) ∈ P, d ∈ D

Objective
- min Lt

Constraints
- Strip length bound: Lt − x_i ≥ L_i, ∀ i ∈ R
- Exact four-way separation choice: Σ_{d ∈ D} z_{i,j,d} = 1, ∀ (i,j) ∈ P
- Left separation (x_i + L_i ≤ x_j when z_{i,j,LeftOf} = 1): x_i − x_j + U · z_{i,j,LeftOf} ≤ U − L_i, ∀ (i,j) ∈ P
- Right separation (x_j + L_j ≤ x_i when z_{i,j,RightOf} = 1): x_j − x_i + U · z_{i,j,RightOf} ≤ U − L_j, ∀ (i,j) ∈ P
- Above separation (y_i − H_i ≥ y_j when z_{i,j,Above} = 1): y_j − y_i + W · z_{i,j,Above} ≤ W − H_i, ∀ (i,j) ∈ P
- Below separation (y_j − H_j ≥ y_i when z_{i,j,Below} = 1): y_i − y_j + W · z_{i,j,Below} ≤ W − H_j, ∀ (i,j) ∈ P
