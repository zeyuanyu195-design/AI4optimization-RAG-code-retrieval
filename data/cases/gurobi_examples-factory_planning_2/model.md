Sets
- T: ordered planning months (data/months.csv: month), with first month t_1, last month t_{|T|}, and predecessor t−1 for t ∈ T \ {t_1}
- P: products (data/products.csv: product)
- M: machine types (data/machines.csv: machine)

Parameters
- π_p: profit contribution per unit of product p sold, in USD (data/products.csv: profit_per_unit)
- n_m: number of installed machines of type m (data/machines.csv: installed)
- r_m: required number of maintenance machine-months for machine type m over the horizon (data/machines.csv: down_req)
- a_{m,p}: hours required on machine type m per unit of product p manufactured (data/machine_time.csv: hours_per_unit; 0 if unlisted)
- u_{t,p}: maximum sales of product p in month t (data/max_sales.csv: max_sales)
- h: monthly inventory holding cost per unit (data/parameters.csv: holding_cost)
- I_max: maximum end-of-month inventory per product (data/parameters.csv: max_inventory)
- I_end: required terminal inventory per product at the end of month t_{|T|} (data/parameters.csv: store_target)
- σ, τ, ω: shifts per day, hours per shift, and working days per month (data/parameters.csv: shifts_per_day, hours_per_shift, working_days_per_month)
- H = σ · τ · ω: operating hours available per active machine per month

Variables
- make_{t,p} ≥ 0, continuous: units of product p manufactured in month t, ∀ t ∈ T, p ∈ P
- 0 ≤ store_{t,p} ≤ I_max, continuous: units of product p held in inventory at the end of month t, ∀ t ∈ T, p ∈ P
- 0 ≤ sell_{t,p} ≤ u_{t,p}, continuous: units of product p sold in month t, ∀ t ∈ T, p ∈ P
- 0 ≤ repair_{t,m} ≤ r_m, integer: number of machines of type m down for maintenance in month t, ∀ t ∈ T, m ∈ M

Objective
- max Σ_{t∈T} Σ_{p∈P} (π_p · sell_{t,p} − h · store_{t,p})

Constraints
- Initial material balance: make_{t_1,p} = sell_{t_1,p} + store_{t_1,p}, ∀ p ∈ P
- Multi-period material balance: store_{t−1,p} + make_{t,p} = sell_{t,p} + store_{t,p}, ∀ t ∈ T \ {t_1}, p ∈ P
- Terminal inventory target: store_{t_{|T|},p} = I_end, ∀ p ∈ P
- Machine capacity: Σ_{p∈P} a_{m,p} · make_{t,p} + H · repair_{t,m} ≤ H · n_m, ∀ t ∈ T, m ∈ M
- Maintenance quota: Σ_{t∈T} repair_{t,m} = r_m, ∀ m ∈ M
