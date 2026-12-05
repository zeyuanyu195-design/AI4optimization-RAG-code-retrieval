Sets
- V = {0, 1, …, n − 1}: ordered cities of cardinality n = |V|, with origin city 0 and non-origin cities V_+ = V ∖ {0} (data/cities.csv: city)
- A = {(i, j) ∈ V × V : i ≠ j}: directed inter-city tour arcs (data/distances.csv: city_i, city_j)
- A_f = {(i, j) ∈ A : j ≠ 0}: directed arcs carrying single-commodity connectivity flow from origin 0 to V_+

Parameters
- c_{i,j}: geographical travel distance along directed arc (i, j) ∈ A (data/distances.csv: distance)

Variables
- x_{i,j} ∈ {0, 1}, binary: 1 if directed arc (i, j) ∈ A is traversed in the tour, 0 otherwise, ∀ (i, j) ∈ A
- f_{i,j} ≥ 0, continuous: connectivity flow carried on directed arc (i, j) ∈ A_f, ∀ (i, j) ∈ A_f

Objective
- min Σ_{(i,j)∈A} c_{i,j} · x_{i,j}

Constraints
- City out-degree: Σ_{j ∈ V ∖ {i}} x_{i,j} = 1, ∀ i ∈ V
- City in-degree: Σ_{j ∈ V ∖ {i}} x_{j,i} = 1, ∀ i ∈ V
- Origin connectivity dispatch: Σ_{j∈V_+} f_{0,j} = n − 1
- Non-origin flow conservation: Σ_{j ∈ V ∖ {i}} f_{j,i} − Σ_{j ∈ V_+ ∖ {i}} f_{i,j} = 1, ∀ i ∈ V_+
- Origin-arc flow capacity: f_{0,j} − (n − 1) · x_{0,j} ≤ 0, ∀ j ∈ V_+
- Non-origin-arc flow capacity: f_{i,j} − (n − 2) · x_{i,j} ≤ 0, ∀ i, j ∈ V_+ (i ≠ j)
