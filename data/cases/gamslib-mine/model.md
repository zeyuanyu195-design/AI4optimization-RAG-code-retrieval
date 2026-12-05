Sets
- L: ordered index set of size N = |L| with 1-based ordinal position ord(·), used for depth levels l ∈ L, rows i ∈ L, and columns j ∈ L (data/levels.csv: level)
- K: four overlying neighbor directions (data/neighbors.csv: direction)
- D = {(l, i, j) ∈ L³ : ord(l) + ord(i) ≤ N + 1 ∧ ord(l) + ord(j) ≤ N + 1}: complete set of mine blocks (also listed in data/blocks.csv: level, row, col)
- C = {(l, i, j) ∈ L³ : ord(l) + ord(i) ≤ N ∧ ord(l) + ord(j) ≤ N}: base triples whose underlying block (l^{+1}, i, j) ∈ D has four overlying neighbors in D

Parameters
- cost_l: extraction cost of a block at level l (levels.csv: extraction_cost)
- li_k, lj_k ∈ {0, 1}: ordinal row and column offsets for neighbor direction k (neighbors.csv: row_offset, col_offset)
- conc_{l,i,j}: estimated ore concentration in percent metal for block (l, i, j) ∈ D (blocks.csv: ore_concentration_pct)
- V: value of a 100%-metal block (parameters.csv: full_metal_block_value)
- π_{l,i,j} = conc_{l,i,j} · V / 100 − cost_l: net profit of extracting block (l, i, j) ∈ D

Variables
- 0 ≤ x_{l,i,j} ≤ 1, continuous: fraction of block (l, i, j) extracted, ∀ (l, i, j) ∈ D

Objective
- max Σ_{(l,i,j)∈D} π_{l,i,j} x_{l,i,j}

Constraints
- Slope precedence: x_{l, i^{+li_k}, j^{+lj_k}} − x_{l^{+1}, i, j} ≥ 0, ∀ k ∈ K, (l, i, j) ∈ C (where u^{+δ} denotes the element of L at ordinal position ord(u) + δ)
