Sets
- D: ordered set of dice, with 1-based ordinal ord(d) ∈ {1, …, |D|} and cyclic successor next(d) (data/dice.csv: die)
- F = (f_1, …, f_{|F|}): ordered set of faces on each die (data/faces.csv: face)

Parameters
- flo: minimum allowed face value (parameters.csv: lowest_face_value)
- fup = |D| · |F|: maximum allowed face value (derived from |D|, |F|)
- M = fup − flo + 1: big-M dominance constant

Variables
- wnx ∈ ℝ, continuous: common number of pairwise face wins achieved by each die against its cyclic successor
- fval_{d,f} ∈ [flo, fup], continuous (fixed to fval_{d_1,f_1} = flo): value assigned to face f of die d, ∀ d ∈ D, f ∈ F
- comp_{d,f,f'} ∈ {0, 1}, binary: 1 if face f of die d beats face f' of next(d) by at least 1, ∀ d ∈ D, f ∈ F, f' ∈ F

Objective
- max wnx

Constraints
- Common win count: Σ_{f∈F} Σ_{f'∈F} comp_{d,f,f'} − wnx = 0, ∀ d ∈ D
- Non-transitive dominance relation: fval_{d,f} − fval_{next(d),f'} − M · comp_{d,f,f'} ≥ 1 − M, ∀ d ∈ D, f ∈ F, f' ∈ F
- Distinct ordered faces per die: fval_{d,f_{k-1}} − fval_{d,f_k} ≤ −1, ∀ d ∈ D, k ∈ {2, …, |F|}
