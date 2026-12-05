Sets
- M = {1..n}: retailers s (instance.json: num_retailers, retailers[].id); M' = {0} ∪ M: all vertices including supplier 0
- T = {1..H}: delivery periods t (time_horizon); T' = {1..H+1}: extended inventory-accounting horizon
- S ⊆ M (|S| ≥ 2): retailer subsets for subtour elimination

Parameters (from data/instance.json)
- B_0, r_0, h_0: supplier starting inventory, per-period production rate, and unit holding cost (supplier)
- I_{s,0}, r_s, U_s, h_s: starting inventory, per-period demand, max inventory, and unit holding cost of retailer s ∈ M (retailers)
- C: vehicle capacity (vehicle_capacity)
- c_{ij}: symmetric travel cost between vertices i, j ∈ M' (distance_matrix)

Variables
- x_{st} ≥ 0, continuous: quantity shipped to retailer s ∈ M in period t ∈ T
- B_t, continuous (free): supplier inventory at period t ∈ T'
- I_{st} ≥ 0, continuous: inventory of retailer s ∈ M at period t ∈ T'
- z_{it} ∈ {0,1}: 1 if vertex i ∈ M' is visited in period t ∈ T
- y^t_{i0} ∈ {0,1,2}, integer: traversals of supplier–retailer edge (i, 0) in period t ∈ T, ∀ i ∈ M
- y^t_{ij} ∈ {0,1}: traversal of retailer–retailer edge (i, j) in period t ∈ T, ∀ i, j ∈ M with j < i

Objective
- Minimize supplier and retailer holding costs over T' plus routing costs over T:
  min Σ_{t∈T'} h_0 · B_t + Σ_{s∈M} Σ_{t∈T'} h_s · I_{st} + Σ_{t∈T} Σ_{i∈M'} Σ_{j∈M': j<i} c_{ij} · y^t_{ij}

Constraints
- Supplier inventory balance: B_1 = B_0; B_t − B_{t−1} + Σ_{s∈M} x_{s,t−1} = r_0, ∀ t ∈ T' ∖ {1}
- Supplier availability: B_t − Σ_{s∈M} x_{st} ≥ 0, ∀ t ∈ T
- Retailer inventory balance: I_{s,1} = I_{s,0}, ∀ s ∈ M; I_{st} − I_{s,t−1} − x_{s,t−1} = −r_s, ∀ s ∈ M, t ∈ T' ∖ {1}
- Order-up-to policy: x_{st} + I_{st} − U_s · z_{st} ≥ 0, x_{st} + I_{st} ≤ U_s, and x_{st} − U_s · z_{st} ≤ 0, ∀ s ∈ M, t ∈ T
- Vehicle capacity and depot visit: Σ_{s∈M} x_{st} ≤ C and Σ_{s∈M} x_{st} − C · z_{0t} ≤ 0, ∀ t ∈ T
- Tour degree: Σ_{j∈M': j<i} y^t_{ij} + Σ_{j∈M': j>i} y^t_{ji} − 2 · z_{it} = 0, ∀ i ∈ M', t ∈ T
- Subtour elimination: Σ_{i∈S} Σ_{j∈S: j<i} y^t_{ij} − Σ_{i∈S∖{k}} z_{it} ≤ 0, ∀ S ⊆ M (|S| ≥ 2), k ∈ S, t ∈ T
