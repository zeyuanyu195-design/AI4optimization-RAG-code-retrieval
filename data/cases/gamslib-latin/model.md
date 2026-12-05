Sets
- S: squares (data/squares.csv: square)
- K: grid rows (data/rows.csv: row)
- L: grid columns (data/columns.csv: column)
- V: symbol values (data/values.csv: value)
- F ⊆ S × V × K × L: pre-assigned cell entries (data/fixed_cells.csv: square, value, row, column)

Parameters
- None beyond set and fixed-entry memberships.

Variables
- y_{svkl} ∈ {0,1}: 1 if square s assigns symbol value v to cell (k,l), ∀ s ∈ S, v ∈ V, k ∈ K, l ∈ L

Objective
- min Σ_{s∈S} Σ_{v∈V} Σ_{k∈K} Σ_{l∈L} y_{svkl}

Constraints
- One value per cell: Σ_{v∈V} y_{svkl} = 1, ∀ s ∈ S, k ∈ K, l ∈ L
- Column uniqueness: Σ_{k∈K} y_{svkl} = 1, ∀ s ∈ S, v ∈ V, l ∈ L
- Row uniqueness: Σ_{l∈L} y_{svkl} = 1, ∀ s ∈ S, v ∈ V, k ∈ K
- Distinctness across squares per cell: Σ_{s∈S} y_{svkl} ≤ 1, ∀ v ∈ V, k ∈ K, l ∈ L
- Fixed entries: y_{svkl} = 1, ∀ (s,v,k,l) ∈ F
