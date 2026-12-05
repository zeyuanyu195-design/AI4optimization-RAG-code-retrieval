Sets
- D: ordered set of dice (data/dice.csv: die), with 1-based index ord(d) ∈ {1, …, |D|} and cyclic successor next(d)
- F: ordered set of faces per die (data/faces.csv: face), with 1-based index ord(f) ∈ {1, …, |F|}

Parameters
- M = |D| · |F|: total number of faces across all dice and big-M constant (derived from |D|, |F|)
- v_{d',f'} = |F| · (ord(d') − 1) + ord(f'): unique candidate integer value indexed by (d', f') ∈ D × F, spanning {1, …, M}

Variables
- wnx ∈ ℝ, continuous: common number of winning face pairs per die against its cyclic successor
- fval_{d,f} ∈ [1, M], continuous (fixed to fval_{d,f} = 1 for ord(d) = 1, ord(f) = 1): value assigned to face f of die d, ∀ d ∈ D, f ∈ F
- comp_{d,f,f'} ∈ {0, 1}, binary: 1 if face f of die d beats face f' of next(d), ∀ d ∈ D, f ∈ F, f' ∈ F
- fmap_{d,f,d',f'} ∈ {0, 1}, binary: 1 if candidate value v_{d',f'} is assigned to face f of die d, ∀ d ∈ D, f ∈ F, d' ∈ D, f' ∈ F

Objective
- max wnx

Constraints
- Equal win count (eq1): Σ_{f∈F} Σ_{f'∈F} comp_{d,f,f'} − wnx = 0, ∀ d ∈ D
- Dominance relation (eq2): fval_{d,f} − fval_{next(d),f'} − M · comp_{d,f,f'} ≥ 1 − M, ∀ d ∈ D, f ∈ F, f' ∈ F
- Strictly ordered faces on each die (eq3): fval_{d,f_{k-1}} − fval_{d,f_k} ≤ −1, ∀ d ∈ D, k ∈ {2, …, |F|}
- Face value assignment (eq4): Σ_{d'∈D} Σ_{f'∈F} v_{d',f'} · fmap_{d,f,d',f'} − fval_{d,f} = 0, ∀ d ∈ D, f ∈ F
- Unique use of every integer value (eq5): Σ_{d∈D} Σ_{f∈F} fmap_{d,f,d',f'} = 1, ∀ d' ∈ D, f' ∈ F
