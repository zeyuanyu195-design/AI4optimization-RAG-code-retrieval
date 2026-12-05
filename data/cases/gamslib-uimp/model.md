Sets
- I: ordered planning periods (data/periods.csv: period), with first period i_0 and predecessor prev(i) for i ≠ i_0
- J: production modes (data/modes.csv: mode)
- K: products (data/products.csv: product)
- L: machines (data/machines.csv: machine)
- LK ⊆ L × K: eligible machine–product pairs (data/machine_products.csv: machine, product)
- O ⊆ I × J × K × L: overridden machine-hour tuples (data/machine_hour_overrides.csv: period, mode, product, machine)

Parameters
- Δa_i: period machine-hour availability adjustment (periods.csv: availability_add)
- s_k: unit storage cost of product k (products.csv: storage_cost)
- h_k: storage capacity of product k (products.csv: storage_capacity)
- mh_{l,k}: base machine hours per unit for (l,k) ∈ LK (machine_products.csv: base_hours_per_unit)
- tc_{l,k}: base unit production cost for (l,k) ∈ LK (machine_products.csv: base_cost)
- Δmh_{i,j}: machine-hour adjustment for period i, mode j (period_modes.csv: mh_add)
- Δtc_{i,j}: production-cost adjustment for period i, mode j (period_modes.csv: cost_add)
- av_{l,j}: base available hours for machine l in mode j (machine_availability.csv: base_hours)
- t^{ovr}_{i,j,k,l}: overridden machine hours per unit for (i,j,k,l) ∈ O (machine_hour_overrides.csv: hours_per_unit)
- p_{i,k}: selling price of product k in period i (period_products.csv: selling_price)
- d_{i,k}: minimum demand of product k in period i (period_products.csv: demand)
- t_{i,j,k,l} = t^{ovr}_{i,j,k,l} if (i,j,k,l) ∈ O else mh_{l,k} + Δmh_{i,j}: required machine hours per unit, ∀ i ∈ I, j ∈ J, (l,k) ∈ LK
- c_{i,j,k,l} = tc_{l,k} + Δtc_{i,j}: unit production cost, ∀ i ∈ I, j ∈ J, (l,k) ∈ LK
- a_{i,j,l} = av_{l,j} + Δa_i: available machine hours, ∀ i ∈ I, j ∈ J, l ∈ L

Variables
- x_{i,j,k,l} ≥ 0, continuous: units of product k produced on machine l in period i and mode j, ∀ i ∈ I, j ∈ J, (l,k) ∈ LK
- 0 ≤ y_{i,k} ≤ h_k, continuous: units of product k stored at the end of period i, ∀ i ∈ I, k ∈ K
- z_{i,k} ≥ d_{i,k}, continuous: units of product k sold in period i, ∀ i ∈ I, k ∈ K

Objective
- max Σ_{i∈I} Σ_{k∈K} p_{i,k} z_{i,k} − Σ_{i∈I} Σ_{k∈K} s_k y_{i,k} − Σ_{i∈I} Σ_{j∈J} Σ_{(l,k)∈LK} c_{i,j,k,l} x_{i,j,k,l}

Constraints
- Machine availability: Σ_{k : (l,k)∈LK} t_{i,j,k,l} x_{i,j,k,l} ≤ a_{i,j,l}, ∀ i ∈ I, j ∈ J, l ∈ L
- Inventory balance (first period i = i_0): Σ_{j∈J} Σ_{l : (l,k)∈LK} x_{i_0,j,k,l} − y_{i_0,k} − z_{i_0,k} = 0, ∀ k ∈ K
- Inventory balance (subsequent periods i ∈ I ∖ {i_0}): Σ_{j∈J} Σ_{l : (l,k)∈LK} x_{i,j,k,l} + y_{prev(i),k} − y_{i,k} − z_{i,k} = 0, ∀ i ∈ I ∖ {i_0}, k ∈ K
