Sets
- P: manufactured products (data/products.csv: product)
- R: raw materials (data/raw_materials.csv: raw_material)
- TL = {τ_1, …, τ_{|TL|}}: ordered extended periods, with τ_first = τ_1, τ_last = τ_{|TL|}, and succ(τ) denoting the immediate successor of τ (data/periods.csv: period)
- T ⊂ TL: active production periods, where is_production_period = 1 (data/periods.csv: period, is_production_period)

Parameters
- b_r: maximum initial stock of raw material r at the beginning of τ_first (raw_materials.csv: initial_stock)
- d_r: storage cost per unit of raw material r at the beginning of each active period t ∈ T (raw_materials.csv: storage_cost)
- f_r: terminal residual value per unit of raw material r at τ_last (raw_materials.csv: residual_value)
- a_{r,p}: units of raw material r required per unit of product p (material_inputs.csv: input_per_unit)
- c_{p,t}: unit profit from producing product p in period t ∈ T (unit_profits.csv: unit_profit)
- m: maximum total production per active period (parameters.csv: max_production)

Variables
- x_{p,t} ≥ 0, continuous: production quantity of product p in active period t, ∀ p ∈ P, t ∈ T
- 0 ≤ s_{r,τ_first} ≤ b_r, continuous: initial stock of raw material r placed in storage at the start of τ_first, ∀ r ∈ R
- s_{r,τ} ≥ 0, continuous: stock of raw material r in storage at the start of period τ, ∀ r ∈ R, τ ∈ TL \ {τ_first}

Objective
- max Σ_{p∈P} Σ_{t∈T} c_{p,t} · x_{p,t} − Σ_{r∈R} Σ_{t∈T} d_r · s_{r,t} + Σ_{r∈R} f_r · s_{r,τ_last}

Constraints
- Production capacity: Σ_{p∈P} x_{p,t} ≤ m, ∀ t ∈ T
- Raw-material inventory balance: s_{r,succ(t)} − s_{r,t} + Σ_{p∈P} a_{r,p} · x_{p,t} = 0, ∀ r ∈ R, t ∈ T
