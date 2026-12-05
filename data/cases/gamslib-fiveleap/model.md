Sets
- R: ordered board rows, with 1-based ordinal index ord(r) (data/rows.csv: row)
- C: ordered board columns, with 1-based ordinal index ord(c) (data/columns.csv: col)
- S ⊆ R × C: designated starting square(s) (data/start_square.csv: row, col)
- M = {(r, c, r', c') ∈ R × C × R × C : (ord(r) − ord(r'))² + (ord(c) − ord(c'))² = L²}: legal leaper moves

Parameters
- L²: squared Euclidean step length of a legal move (data/parameters.csv: squared_move_length)
- s₀: fixed move-order value at the starting square (data/parameters.csv: start_move_number)
- N = |R| · |C|: total number of squares on the board

Variables
- x_{r,c,r',c'} ∈ {0, 1}: 1 if the tour moves directly from square (r, c) to square (r', c'), ∀ (r, c, r', c') ∈ M
- u_{r,c} ≥ 0, continuous (with u_{r,c} = s₀ for (r, c) ∈ S): move-order variable at square (r, c), ∀ r ∈ R, c ∈ C

Objective
- min Σ_{(r,c,r',c')∈M} x_{r,c,r',c'}

Constraints
- Outgoing move per square: Σ_{(r',c'): (r,c,r',c')∈M} x_{r,c,r',c'} = 1, ∀ r ∈ R, c ∈ C
- Incoming move per square: Σ_{(r,c): (r,c,r',c')∈M} x_{r,c,r',c'} = 1, ∀ r' ∈ R, c' ∈ C
- Move ordering (subtour elimination): u_{r,c} − u_{r',c'} + N · x_{r,c,r',c'} ≤ N − 1, ∀ (r, c, r', c') ∈ M with (r', c') ∉ S
