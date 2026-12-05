Sets
- N: cities (cities.csv: city)
- A ⊆ N×N: directed arcs; (a,b) ∈ A and (b,a) ∈ A for every road listed in roads.csv (city_a, city_b)

Parameters
- u_ab: length of the road between a and b (roads.csv: distance)
- c_ab = max(u_ab, u_ba): length of directed arc (a,b) ∈ A (derived, symmetric)

Variables
- x_sab ≥ 0, continuous: flow originating at city s on arc (a,b), ∀ s ∈ N, (a,b) ∈ A

Objective
- min Σ_{s∈N} Σ_{(a,b)∈A} c_ab · x_sab

Constraints
- Node balance: Σ_{a:(a,j)∈A} x_saj ≥ Σ_{b:(j,b)∈A} x_sjb + 1, ∀ s ∈ N, j ∈ N, j ≠ s
