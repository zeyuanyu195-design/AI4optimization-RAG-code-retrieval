Sets
- X = (x_1, …, x_{|X|}): ordered coordinate labels along each cube axis (data/coordinates.csv: label)
- D = {incr, decr}: increasing and decreasing line directions (data/directions.csv: direction), with S = X ∪ D
- B: monochromatic bound types (data/bounds.csv: bound)
- LD ⊆ S^3: unique line triples {(incr, y, z), (x, incr, z), (x, y, incr) : x, y, z ∈ X} ∪ {(incr, d, z), (x, incr, d), (d, y, incr) : x, y, z ∈ X, d ∈ D} ∪ {(incr, d, d') : d, d' ∈ D}

Parameters
- ls_b: sign multiplier on line cell sum for bound b (bounds.csv: sign), ∀ b ∈ B
- lr_b: right-hand-side offset for bound b (bounds.csv: rhs), ∀ b ∈ B
- N_black = ⌊|X|^3 / 2⌋: required total number of black balls (derived from |X|)
- γ(k, s): coordinate in X at step k ∈ {1, …, |X|} under selector s ∈ S, equal to x_k if s = incr, x_{|X|+1−k} if s = decr, and s if s ∈ X

Variables
- core_{x,y,z} ∈ {0, 1}, binary: 1 if cell (x, y, z) contains a black ball (0 if white), ∀ x, y, z ∈ X
- line_{s_1,s_2,s_3} ≥ 0, continuous: indicator equal to 1 when line (s_1, s_2, s_3) is monochromatic, ∀ (s_1, s_2, s_3) ∈ LD

Objective
- min Σ_{(s_1,s_2,s_3)∈LD} line_{s_1,s_2,s_3}

Constraints
- Black ball count: Σ_{x∈X} Σ_{y∈X} Σ_{z∈X} core_{x,y,z} = N_black
- Monochromatic line detection: ls_b · Σ_{k=1}^{|X|} core_{γ(k,s_1), γ(k,s_2), γ(k,s_3)} − line_{s_1,s_2,s_3} ≤ lr_b, ∀ (s_1, s_2, s_3) ∈ LD, b ∈ B
