Sets
- K: products (data/products.csv: product)
- T = (t_1, …, t_{|T|}): ordered time periods (data/periods.csv: period), with final period t_last = t_{|T|}
- J: production resources (data/resources.csv: resource)
- KJ ⊆ K × J: pairs (k, j) where product k uses resource j (data/product_resources.csv: product, resource)

Parameters
- s_k, h_k: fixed setup cost and unit holding cost for product k (data/products.csv: setup_cost, holding_cost)
- d_{k,t}: demand of product k in period t (data/demands.csv: demand)
- D_k = Σ_{τ∈T} d_{k,τ}: total horizon demand of product k, ∀ k ∈ K
- c_{j,t}: production capacity of resource j in period t (data/capacities.csv: capacity)

Variables
- X_{k,t} ≥ 0, continuous: production lot size of product k in period t, ∀ k ∈ K, t ∈ T
- Y_{k,t} ∈ {0, 1}, binary: 1 if product k is manufactured in period t, ∀ k ∈ K, t ∈ T
- Z_{k,t} ≥ 0, continuous (with Z_{k,t_last} = 0): ending stock of product k in period t, ∀ k ∈ K, t ∈ T

Objective
- min Σ_{k∈K} Σ_{t∈T} (s_k · Y_{k,t} + h_k · Z_{k,t})

Constraints
- First-period stock balance: Z_{k,t_1} − X_{k,t_1} = −d_{k,t_1}, ∀ k ∈ K
- Subsequent-period stock balance: Z_{k,t_m} − Z_{k,t_{m−1}} − X_{k,t_m} = −d_{k,t_m}, ∀ k ∈ K, m ∈ {2, …, |T|}
- Setup forcing (big-M): X_{k,t} − D_k · Y_{k,t} ≤ 0, ∀ k ∈ K, t ∈ T
- Resource capacity: Σ_{k : (k,j)∈KJ} X_{k,t} ≤ c_{j,t}, ∀ j ∈ J, t ∈ T
