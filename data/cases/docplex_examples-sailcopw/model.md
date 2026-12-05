Sets
- T = {1, …, |T|}: active production periods in chronological order (data/demands.csv: period)
- T_0 = {0} ∪ T: extended period set including initial period 0

Parameters
- d_t: boat demand in period t ∈ T (demands.csv: demand)
- c^{reg}: unit production cost up to regular capacity (parameters.csv: regular_cost)
- K: regular per-period boat production capacity breakpoint (parameters.csv: capacity)
- c^{ext}: marginal production cost per boat above capacity K, with c^{ext} ≥ c^{reg} (parameters.csv: extra_cost)
- s_0: initial boat inventory at period 0 (parameters.csv: initial_inventory)
- h: inventory holding cost per boat at the end of each period t ∈ T (parameters.csv: inventory_cost)

Variables
- b_t ≥ 0, continuous: boats produced in period t, ∀ t ∈ T
- s_t ≥ 0, continuous: boat inventory at the end of period t, ∀ t ∈ T_0
- y_t ≥ 0, continuous: piecewise-linear production cost in period t, ∀ t ∈ T

Objective
- min Σ_{t∈T} (y_t + h · s_t)

Constraints
- Initial inventory: s_0 = initial_inventory
- Inventory balance: b_t + s_{t−1} − s_t = d_t, ∀ t ∈ T
- Piecewise-linear cost (regular segment): y_t − c^{reg} · b_t ≥ 0, ∀ t ∈ T
- Piecewise-linear cost (above-capacity segment): y_t − c^{ext} · b_t ≥ K · (c^{reg} − c^{ext}), ∀ t ∈ T
