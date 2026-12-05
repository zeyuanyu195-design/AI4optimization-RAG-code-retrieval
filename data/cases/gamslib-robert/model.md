Sets
- P: products (data/products.csv: product)
- R: raw materials (data/raw_materials.csv: material)
- TT: ordered long-horizon periods (data/periods.csv: period), with first period t_1 = TT[0], terminal period t_end = TT[|TT|−1], and active production subset T = {t ∈ TT : is_active = 1}

Parameters
- a_{r,p}: units of raw material r required per unit of product p (data/input_coefficients.csv: coefficient)
- c_{p,t}: expected unit profit of product p in active period t ∈ T (data/profits.csv: unit_profit)
- u_r: maximum opening stock of raw material r in first period t_1 (data/raw_materials.csv: max_initial_stock)
- h_r: storage cost per unit of opening stock of raw material r in active periods (data/raw_materials.csv: storage_cost)
- v_r: residual value per unit of closing/terminal stock of raw material r at t_end (data/raw_materials.csv: residual_value)
- m: maximum total production per active period (data/parameters.csv: max_production)

Variables
- x_{p,t} ≥ 0, continuous: production and sales of product p in active period t, ∀ p ∈ P, t ∈ T
- s_{r,t} ≥ 0, continuous (with s_{r,t_1} ≤ u_r): opening stock of raw material r in period t, ∀ r ∈ R, t ∈ TT

Objective
- max Σ_{t∈T} Σ_{p∈P} c_{p,t} · x_{p,t} − Σ_{t∈T} Σ_{r∈R} h_r · s_{r,t} + Σ_{r∈R} v_r · s_{r,t_end}

Constraints
- Production capacity: Σ_{p∈P} x_{p,t} ≤ m, ∀ t ∈ T
- Raw-material stock balance: s_{r,t_{k+1}} − s_{r,t_k} + Σ_{p∈P} a_{r,p} · x_{p,t_k} = 0, ∀ r ∈ R, ∀ consecutive (t_k, t_{k+1}) in TT
