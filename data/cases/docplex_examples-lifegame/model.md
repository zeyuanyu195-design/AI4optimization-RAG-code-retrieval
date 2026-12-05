Sets
- N: Moore neighbor offset pairs (dx, dy) with size |N| (data/neighbors.csv: dx, dy)
- G = {0, …, n+1}: extended grid indices; I = {1, …, n}: interior indices (n from data/parameters.csv: board_size)
- H1 = {1, …, ⌈n/2⌉}, H2 = {⌈n/2⌉ + 1, …, n − 1}: symmetry-breaking index subsets

Parameters
- n, a_min, a_max, b_birth, b_edge: board size, live-cell neighbor bounds, birth count, and boundary-triple cap (data/parameters.csv: board_size, min_live_neighbors_alive, max_live_neighbors_alive, birth_neighbors, max_boundary_triple_alive)

Variables
- x_ij ∈ {0, 1}: 1 if cell (i, j) is living, ∀ (i, j) ∈ G × G
- y_ij ∈ {0, 1}: 1 if dead interior cell (i, j) avoids birth via overcrowding (neighbor sum ≥ b_birth + 1), ∀ (i, j) ∈ I × I

Objective
- max Σ_{i∈G} Σ_{j∈G} x_ij

Constraints
- Dead border: x_ij = 0, ∀ (i, j) ∈ (G × G) ∖ (I × I)
- No isolation death: a_min · x_ij − Σ_{(dx,dy)∈N} x_{i+dx,j+dy} ≤ 0, ∀ (i, j) ∈ I × I
- No overcrowding death: (|N| − a_max) · x_ij + Σ_{(dx,dy)∈N} x_{i+dx,j+dy} ≤ |N|, ∀ (i, j) ∈ I × I
- Dead-cell non-birth upper branch: Σ_{(dx,dy)∈N} x_{i+dx,j+dy} − (a_max − b_birth + 1) · x_ij − (|N| − b_birth + 1) · y_ij ≤ b_birth − 1, ∀ (i, j) ∈ I × I
- Dead-cell non-birth lower branch: Σ_{(dx,dy)∈N} x_{i+dx,j+dy} − (b_birth + 1) · y_ij ≥ 0, ∀ (i, j) ∈ I × I
- Extreme column triples: x_{k,d} + x_{k+1,d} + x_{k+2,d} ≤ b_edge, ∀ k ∈ {0, …, n−1}, d ∈ {1, n}
- Extreme row triples: x_{d,k} + x_{d,k+1} + x_{d,k+2} ≤ b_edge, ∀ k ∈ {0, …, n−1}, d ∈ {1, n}
- Row symmetry: Σ_{i∈H1} Σ_{j∈I} x_ij − Σ_{i∈H2} Σ_{j∈I} x_ij ≥ 0
- Column symmetry: Σ_{i∈I} Σ_{j∈H1} x_ij − Σ_{i∈I} Σ_{j∈H2} x_ij ≥ 0
