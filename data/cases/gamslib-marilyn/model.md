Sets
- C: ordered circles with 1-based ordinal ord(c) ∈ {1, …, |C|} (data/circles.csv: circle)
- E_0: listed undirected circle pairs (data/edges.csv: circle1, circle2)
- NET = {(c, c') ∈ C × C : (c, c') ∈ E_0 ∨ (c', c) ∈ E_0}: symmetric directed adjacency arcs (derived)

Parameters
- d_min: minimum required absolute digit difference between adjacent circles (data/parameters.csv: min_neighbor_diff)
- M = |C| − 1 + d_min: big-M disjunctive bound on digit differences (derived)

Variables
- 1 ≤ x_c ≤ |C|, integer: digit placed in circle c, ∀ c ∈ C
- ll_{c,c'} ∈ {0, 1}: 1 if digit in circle c' is larger than digit in circle c, ∀ (c, c') ∈ NET
- y_{c,k} ∈ {0, 1}: 1 if circle c receives ordinal digit ord(k), ∀ c ∈ C, k ∈ C

Objective
- min Σ_{c∈C} x_c

Constraints
- Smaller-neighbor disjunction: x_{c'} − x_c − M · ll_{c,c'} ≤ −d_min, ∀ (c, c') ∈ NET
- Larger-neighbor disjunction: x_{c'} − x_c + M · ll_{c',c} ≥ d_min, ∀ (c, c') ∈ NET
- Antisymmetric link orientation: ll_{c,c'} + ll_{c',c} = 1, ∀ (c, c') ∈ NET
- Digit value definition: x_c − Σ_{k∈C} ord(k) · y_{c,k} = 0, ∀ c ∈ C
- One digit per circle: Σ_{k∈C} y_{c,k} = 1, ∀ c ∈ C
- One circle per digit: Σ_{c∈C} y_{c,k} = 1, ∀ k ∈ C
