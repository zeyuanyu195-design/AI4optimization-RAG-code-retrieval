Sets
- I: table rows (data/rows.csv: row), with row-total element i_tot (is_total = 1)
- J: table columns (data/columns.csv: column), with column-total element j_tot (is_total = 1)
- K: table planes (data/planes.csv: plane), with plane-total element k_tot (is_total = 1)
- V ⊆ I × J × K: nonzero table cells (data/cells.csv: row, column, plane)
- S = {(i, j, k) ∈ V : p_{i,j,k} > 0}: confidential cells requiring disclosure protection

Parameters
- d_{i,j,k}: original unprotected cell value for (i, j, k) ∈ V (data/cells.csv: value)
- p_{i,j,k} ≥ 0: required minimum protection perturbation for (i, j, k) ∈ V (data/cells.csv: protection_level)
- M: upper-bound protection multiplier (data/parameters.csv: big_m_multiplier)

Variables
- t_{i,j,k} ∈ (−∞, +∞), continuous: adjusted published value of cell (i, j, k), ∀ i ∈ I, j ∈ J, k ∈ K
- adjp_{i,j,k} ≥ 0, continuous: upward adjustment on cell (i, j, k), ∀ (i, j, k) ∈ V
- adjn_{i,j,k} ≥ 0, continuous: downward adjustment on cell (i, j, k), ∀ (i, j, k) ∈ V
- b_{i,j,k} ∈ {0, 1}, binary: 1 for upward protection, 0 for downward protection on sensitive cell (i, j, k), ∀ (i, j, k) ∈ S

Objective
- min Σ_{(i,j,k)∈V} (adjp_{i,j,k} + adjn_{i,j,k})

Constraints
- Adjusted cell definition: t_{i,j,k} − adjp_{i,j,k} + adjn_{i,j,k} = d_{i,j,k}, ∀ (i, j, k) ∈ V
- Row adding-up: Σ_{j∈J : (i,j,k)∈V} t_{i,j,k} − 2 · t_{i,j_tot,k} = 0, ∀ i ∈ I, k ∈ K
- Column adding-up: Σ_{i∈I : (i,j,k)∈V} t_{i,j,k} − 2 · t_{i_tot,j,k} = 0, ∀ j ∈ J, k ∈ K
- Plane adding-up: Σ_{k∈K : (i,j,k)∈V} t_{i,j,k} − 2 · t_{i,j,k_tot} = 0, ∀ i ∈ I, j ∈ J
- Sensitive cell disjunctive bounds (∀ (i, j, k) ∈ S):
  - adjn_{i,j,k} + p_{i,j,k} · b_{i,j,k} ≥ p_{i,j,k}
  - adjp_{i,j,k} − p_{i,j,k} · b_{i,j,k} ≥ 0
  - adjn_{i,j,k} + M · p_{i,j,k} · b_{i,j,k} ≤ M · p_{i,j,k}
  - adjp_{i,j,k} − M · p_{i,j,k} · b_{i,j,k} ≤ 0
