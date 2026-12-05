Sets
- C: customers (data/customers.csv: customer)
- S: candidate depot sites (data/sites.csv: site)

Parameters
- cost_{c,s} ≥ 0: cost of satisfying customer c from depot site s (data/satisfaction_costs.csv: cost), ∀ c ∈ C, s ∈ S

Variables
- SiteSelected_s ∈ {0,1}, binary: 1 if candidate depot site s is opened to serve all customers (0 otherwise), ∀ s ∈ S

Objective
- min Σ_{c ∈ C} Σ_{s ∈ S} cost_{c,s} · SiteSelected_s

Constraints
- Single depot selection: Σ_{s ∈ S} SiteSelected_s = 1
