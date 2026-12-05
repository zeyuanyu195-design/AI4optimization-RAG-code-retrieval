Sets
- II: superset of network nodes (data/nodes.csv: node)
- I = {i ∈ II : is_active = 1}: active nodes, partitioned into depot set D = {i ∈ I : is_depot = 1} and active customer set C = I ∖ D (data/nodes.csv)
- A = {(i, j) ∈ I × I : i ≠ j}: allowed directed arcs
- K = {k : is_active = 1}: active vehicles (data/vehicles.csv: vehicle)

Parameters
- (cx_i, cy_i): planar coordinates of node i ∈ I (data/nodes.csv: cx, cy)
- d_{i,j} = ((cx_i − cx_j)^2 + (cy_i − cy_j)^2)^{1/2}: Euclidean distance on arc (i, j) ∈ A
- q_j: customer demand at node j ∈ C (data/nodes.csv: demand)
- Q_k: load capacity of active vehicle k ∈ K (data/vehicles.csv: capacity)
- N = |I|, M_P = |II| − 1

Variables
- X_{i,j,k} ∈ {0, 1}, binary: 1 if active vehicle k traverses arc (i, j), ∀ (i, j) ∈ A, k ∈ K
- P_i ≥ 0, continuous (with P_i = 0 for i ∈ D and P_i ≤ M_P for i ∈ C): tour-order potential of node i, ∀ i ∈ I

Objective
- min Σ_{(i,j)∈A} Σ_{k∈K} d_{i,j} · X_{i,j,k}

Constraints
- Flow conservation: Σ_{i:(i,j)∈A} X_{i,j,k} − Σ_{i:(j,i)∈A} X_{j,i,k} = 0, ∀ j ∈ I, k ∈ K
- Single customer visit: Σ_{i:(i,j)∈A} Σ_{k∈K} X_{i,j,k} = 1, ∀ j ∈ C
- Depot departure: Σ_{j∈C:(i,j)∈A} X_{i,j,k} = 1, ∀ k ∈ K, i ∈ D
- Vehicle capacity: Σ_{(i,j)∈A:j∈C} q_j · X_{i,j,k} ≤ Q_k, ∀ k ∈ K
- MTZ subtour elimination: P_i − P_j + N · Σ_{k∈K} X_{i,j,k} ≤ N − 1 + (N if j ∈ D else 0), ∀ (i, j) ∈ A
