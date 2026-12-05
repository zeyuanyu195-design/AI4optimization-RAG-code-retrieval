Sets
- T = {1, …, n_T}: active planning periods, where n_T = num_periods (data/parameters.csv), and T_0 = {0} ∪ T
- P: manufactured items (data/item_periods.csv: item)
- K: shared production resources (data/resource_capacities.csv: resource)
- Φ ⊆ P × P: direct BOM arcs (i, j) where component i feeds parent j (data/bom.csv: child_item, parent_item)

Parameters
- f_{t,p}, g_{t,p}, c_{t,p}, d_{t,p}, h_{t,p}, UB_{t,p}: setup cost, setup time, unit variable production cost, external demand, physical holding cost, and production upper bound for item p ∈ P in period t ∈ T (data/item_periods.csv)
- a_{t,k,p}: units of resource k ∈ K consumed per unit of item p ∈ P produced in period t ∈ T (data/resource_usage.csv: usage)
- M_{t,k}: capacity of resource k ∈ K in period t ∈ T (data/resource_capacities.csv: capacity)
- φ_{i,j}: units of child item i directly required per unit of parent item j for (i, j) ∈ Φ (data/bom.csv: quantity)
- ρ_{i,j} = φ_{i,j} + Σ_{r:(i,r)∈Φ} φ_{i,r} ρ_{r,j}: transitive BOM units of item i required per unit of downstream item j
- D_{t,p} = d_{t,p} + Σ_{q∈P} ρ_{p,q} d_{t,q}: echelon demand of item p ∈ P in period t ∈ T
- H_{t,p} = h_{t,p} − Σ_{q:(q,p)∈Φ} φ_{q,p} h_{t,q}: incremental echelon holding cost of item p ∈ P in period t ∈ T

Variables
- y_{t,p} ∈ {0, 1}, binary: 1 if item p is set up for production in period t, 0 otherwise, ∀ t ∈ T, p ∈ P
- x_{t,p} ≥ 0, continuous: production quantity of item p in period t, ∀ t ∈ T, p ∈ P
- E_{t,p} ≥ 0, continuous: ending echelon inventory of item p in period t, ∀ t ∈ T_0, p ∈ P

Objective
- min Σ_{t∈T} Σ_{p∈P} (f_{t,p} · y_{t,p} + c_{t,p} · x_{t,p} + H_{t,p} · E_{t,p})

Constraints
- Initial echelon stock: E_{0,p} = 0, ∀ p ∈ P
- Echelon inventory balance: E_{t−1,p} + x_{t,p} − E_{t,p} = D_{t,p}, ∀ t ∈ T, p ∈ P
- Setup forcing and lot-size bound: x_{t,p} − UB_{t,p} · y_{t,p} ≤ 0, ∀ t ∈ T, p ∈ P
- Shared resource capacity: Σ_{p∈P} (a_{t,k,p} · x_{t,p} + g_{t,p} · y_{t,p}) ≤ M_{t,k}, ∀ t ∈ T, k ∈ K
- Echelon stock nonnegativity (physical stock ≥ 0): E_{t,p} − Σ_{q:(p,q)∈Φ} φ_{p,q} · E_{t,q} ≥ 0, ∀ t ∈ T, p ∈ P
