Sets
- P: SKUs (data/skus.csv: sku)
- T: time buckets in order, ord(t) = 1..|T| (data/periods.csv: period)
- K: resources (data/resource_usage.csv: resource)

Parameters
- LT_p, LS_p, I_p: lead time, lot size, initial inventory (skus.csv)
- R_pq: units of component p per unit of parent q (bom.csv: quantity_per_parent; 0 if absent)
- D_pt: external demand (demand.csv; 0 if absent)
- U_pk: capacity fraction of resource k used per unit of p (resource_usage.csv)
- TD_p = Σ_t D_pt + Σ_q R_pq · TD_q: total requirement, computed recursively from the end items
- M_p = max(TD_p, LS_p)

Variables
- x_pt ≥ 0, continuous: quantity of SKU p started in bucket t, ∀ p ∈ P, t ∈ T
- d_pt ∈ {0,1}: 1 if SKU p is produced in bucket t, ∀ p, t

Objective
- min Σ_{p∈P} Σ_{t∈T} (|T| − ord(t) + 1) · x_pt

Constraints
- Requirement: Σ_{t'∈T: ord(t') ≤ ord(t) − LT_p} x_pt' + I_p ≥ Σ_{t'∈T: ord(t') ≤ ord(t)} ( D_pt' + Σ_{q∈P} R_pq · x_qt' ), ∀ p ∈ P, t ∈ T
- Lot size: x_pt ≥ LS_p · d_pt, ∀ p, t
- Production indicator: x_pt ≤ M_p · d_pt, ∀ p, t
- Capacity: Σ_{p∈P} U_pk · x_pt ≤ 1, ∀ t ∈ T, k ∈ K
