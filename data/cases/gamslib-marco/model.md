Sets
- CR: crude oils (data/crudes.csv: crude)
- CI: intermediate commodities (data/intermediates.csv: intermediate), with domestic purchasable subset CD = {ci ∈ CI : is_domestic = 1}
- CF: final products (data/final_products.csv: final_product)
- P: refining processes (data/processes.csv: process)
- M: productive units (data/units.csv: unit), with active subset M_cap = {m ∈ M : Σ_{p∈P} b_{m,p} > 0}
- BP ⊆ CF × CI: allowed blending pairs (data/blending_possibilities.csv: final_product, intermediate)
- Q_lo, Q_up: (final_product, attribute) pairs with limit_type = "lower" or "upper" (data/quality_specs.csv)

Parameters
- pr_{cr}, ur_{cr}: purchase price and upper bound of crude cr (crudes.csv: price, purchase_limit)
- pd_{ci}: domestic purchase price of ci ∈ CD (intermediates.csv: domestic_price)
- pf_{cf}: selling price of final product cf (final_products.csv: price)
- op_p: operating cost of process p (processes.csv: operating_cost)
- k_m: capacity of unit m (units.csv: capacity)
- a_{cr,c,p}: input-output coefficient of commodity c in process p for crude cr, 0 if absent (io_coefficients.csv: coefficient)
- b_{m,p}: capacity utilization of unit m by process p, 0 if absent (capacity_utilization.csv: utilization)
- qs^{lo}_{cf,q}, qs^{up}_{cf,q}: lower and upper quality limits (quality_specs.csv: value)
- at_{ci,q}: crude-independent quality attribute (blend_attributes.csv: value)
- atc^0_{cr,ci,q}: crude-specific quality attribute, 0 if absent (crude_blend_attributes.csv: value)
- atc_{cr,ci,q} = at_{ci,q} if (ci, q) ∈ blend_attributes.csv else atc^0_{cr,ci,q}

Variables
- z_{cr,p} ≥ 0, continuous: operating level of process p on crude cr, ∀ cr ∈ CR, p ∈ P
- x_{cf} ≥ 0, continuous: sales volume of final product cf, ∀ cf ∈ CF
- u_{cr} ≥ 0, continuous: crude oil purchased, ∀ cr ∈ CR
- ui_{cr,ci} ≥ 0, continuous: domestic intermediate purchased for stream cr, ∀ cr ∈ CR, ci ∈ CD
- w_{cr,ci,cf} ≥ 0, continuous: volume of intermediate ci from crude cr blended into cf, ∀ cr ∈ CR, (cf, ci) ∈ BP

Objective
- max Σ_{cf∈CF} pf_{cf} · x_{cf} − Σ_{cr∈CR} pr_{cr} · u_{cr} − Σ_{cr∈CR} Σ_{ci∈CD} pd_{ci} · ui_{cr,ci} − Σ_{cr∈CR} Σ_{p∈P} op_p · z_{cr,p}

Constraints
- Crude balance: Σ_{p∈P} a_{cr,"crude",p} · z_{cr,p} + u_{cr} ≥ 0, ∀ cr ∈ CR
- Intermediate balance: Σ_{p∈P} a_{cr,ci,p} · z_{cr,p} + I(ci ∈ CD) · ui_{cr,ci} − Σ_{cf:(cf,ci)∈BP} w_{cr,ci,cf} ≥ 0, ∀ cr ∈ CR, ci ∈ CI
- Unit capacity: Σ_{p∈P} Σ_{cr∈CR} b_{m,p} · z_{cr,p} ≤ k_m, ∀ m ∈ M_cap
- Crude purchase limit: u_{cr} ≤ ur_{cr}, ∀ cr ∈ CR
- Blending balance: x_{cf} − Σ_{cr∈CR} Σ_{ci:(cf,ci)∈BP} w_{cr,ci,cf} = 0, ∀ cf ∈ CF
- Quality lower bound: Σ_{cr∈CR} Σ_{ci:(cf,ci)∈BP} atc_{cr,ci,q} · w_{cr,ci,cf} − qs^{lo}_{cf,q} · x_{cf} ≥ 0, ∀ (cf, q) ∈ Q_lo
- Quality upper bound: Σ_{cr∈CR} Σ_{ci:(cf,ci)∈BP} atc_{cr,ci,q} · w_{cr,ci,cf} − qs^{up}_{cf,q} · x_{cf} ≤ 0, ∀ (cf, q) ∈ Q_up
