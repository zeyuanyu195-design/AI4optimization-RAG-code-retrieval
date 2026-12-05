Sets
- I: ordered set of cities (data/cities.csv: city), with cardinality n = |I| and origin city r = first element of I
- LT ⊂ I × I: lower-triangular unordered city pairs (i, j) with ord(i) > ord(j) (data/distances.csv: city_i, city_j)
- A = {(u, v) ∈ I × I : u ≠ v, v ≠ r}: directed arcs carrying connectivity flow from origin r to all other cities

Parameters
- d_{ij}: symmetric travel distance between cities i and j, ∀ (i, j) ∈ LT (data/distances.csv: distance)

Variables
- x_{ij} ∈ {0, 1}, binary: 1 if undirected link {i, j} is included in the tour, ∀ (i, j) ∈ LT
- f_{uv} ≥ 0, continuous: single-commodity connectivity flow on directed arc (u, v), ∀ (u, v) ∈ A (static Gavish-Graves reformulation replacing iterative subtour-elimination loop cuts)

Objective
- min Σ_{(i,j)∈LT} d_{ij} · x_{ij}

Constraints
- Two-matching degree: Σ_{i:(i,k)∈LT} x_{ik} + Σ_{j:(k,j)∈LT} x_{kj} = 2, ∀ k ∈ I
- Origin flow dispatch: Σ_{v∈I∖{r}} f_{rv} = n − 1
- Non-origin flow conservation: Σ_{u∈I∖{k}} f_{uk} − Σ_{v∈I∖{r,k}} f_{kv} = 1, ∀ k ∈ I ∖ {r}
- Origin-edge flow capacity: f_{ri} ≤ (n − 1) · x_{ir}, ∀ (i, r) ∈ LT
- Internal-edge flow capacity: f_{ij} + f_{ji} ≤ (n − 2) · x_{ij}, ∀ (i, j) ∈ LT with j ≠ r
