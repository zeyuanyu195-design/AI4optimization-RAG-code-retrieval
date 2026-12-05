Sets
- K: customer clusters (data/cluster_quotas.csv: cluster)
- J: marketed financial products (data/cluster_quotas.csv: product)
- C: valid (cluster, customer, product) offer triples (data/customer_offers.csv: cluster, customer, product)
- M: distinct (cluster, customer) pairs (k, i) appearing in C; I_k = {i : (k, i) ∈ M}

Parameters
- r_{k,i,j}: expected individual profit from offering product j to customer i in cluster k (data/customer_offers.csv: expected_profit)
- c_{k,i,j}: individual cost of offering product j to customer i in cluster k (data/customer_offers.csv: offering_cost)
- Y_{k,j}: exact number of customers in cluster k to receive product j (data/cluster_quotas.csv: target_offers)
- B: initial campaign budget (data/parameters.csv: initial_budget)
- z: tactical budget correction (data/parameters.csv: budget_correction)
- B' = B + z: total available campaign budget

Variables
- x_{k,i,j} ∈ {0, 1}, binary: 1 if product j is offered to customer i in cluster k, ∀ (k, i, j) ∈ C

Objective
- max Σ_{(k,i,j)∈C} r_{k,i,j} · x_{k,i,j}

Constraints
- Cluster-product offer quota: Σ_{i:(k,i,j)∈C} x_{k,i,j} = Y_{k,j}, ∀ k ∈ K, j ∈ J
- Single offer per customer: Σ_{j:(k,i,j)∈C} x_{k,i,j} ≤ 1, ∀ (k, i) ∈ M
- Campaign budget: Σ_{(k,i,j)∈C} c_{k,i,j} · x_{k,i,j} ≤ B'
