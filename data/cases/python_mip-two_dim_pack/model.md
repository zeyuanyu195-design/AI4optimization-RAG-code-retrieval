Sets
- I: rectangular items (data/items.csv: item)
- S_i = {j ∈ I : h_j ≤ h_i}: items whose height does not exceed item i's height, ∀ i ∈ I
- G_i = {j ∈ I : h_j ≥ h_i}: candidate level-representing items able to host item i, ∀ i ∈ I
- P = {(i, j) ∈ I × I : j ∈ S_i}: valid (level representative, assigned item) pairs

Parameters
- w_i, h_i: width and height of item i ∈ I (data/items.csv: width, height)
- W: horizontal width of the raw-material strip (data/parameters.csv: strip_width)

Variables
- x_{i,j} ∈ {0, 1}, binary: for j = i, 1 if item i opens a level of height h_i; for j ∈ S_i ∖ {i}, 1 if item j is packed into the level opened by item i, ∀ (i, j) ∈ P

Objective
- min Σ_{i∈I} h_i · x_{i,i}

Constraints
- Complete item assignment: Σ_{j∈G_i} x_{j,i} = 1, ∀ i ∈ I
- Level remaining-width capacity: Σ_{j ∈ S_i ∖ {i}} w_j · x_{i,j} − (W − w_i) · x_{i,i} ≤ 0, ∀ i ∈ I
