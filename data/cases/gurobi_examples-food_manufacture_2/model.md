Sets
- T: ordered planning months (data/months.csv: month), with first month t_1, last month t_{|T|}, and predecessor t−1 for t ∈ T \ {t_1}
- K: oil categories (data/categories.csv: category)
- O: raw oils (data/oils.csv: oil), with category k(o) ∈ K and category subsets O_k = {o ∈ O : k(o) = k}
- D ⊆ O × O: logical recipe dependency pairs (o_1, o_2) (data/dependencies.csv: if_oil, then_oil)

Parameters
- C_k: monthly refining capacity in tons for oil category k (data/categories.csv: refining_capacity)
- η_o: hardness rating of raw oil o (data/oils.csv: hardness)
- c_{t,o}: purchase price per ton of raw oil o in month t (data/oil_prices.csv: cost_per_ton)
- p: selling price per ton of finished food (data/parameters.csv: price)
- s_0: initial inventory per raw oil before month t_1, in tons (data/parameters.csv: init_store)
- s_end: required terminal inventory per raw oil at the end of month t_{|T|}, in tons (data/parameters.csv: target_store)
- η_min, η_max: minimum and maximum allowable hardness of the blended product (data/parameters.csv: min_hardness, max_hardness)
- h: monthly inventory holding cost per ton of raw oil stored (data/parameters.csv: holding_cost)
- L: minimum tonnage refined if an oil is used in a month (data/parameters.csv: min_consume)
- N_max: maximum number of distinct oils used in any month (data/parameters.csv: max_ingredients)

Variables
- produce_t ≥ 0, continuous: tons of blended food produced in month t, ∀ t ∈ T
- buy_{t,o} ≥ 0, continuous: tons of raw oil o purchased in month t, ∀ t ∈ T, o ∈ O
- consume_{t,o} ≥ 0, continuous: tons of raw oil o refined and blended in month t, ∀ t ∈ T, o ∈ O
- store_{t,o} ≥ 0, continuous: tons of raw oil o held in storage at the end of month t, ∀ t ∈ T, o ∈ O
- use_{t,o} ∈ {0, 1}, binary: 1 if raw oil o is used in month t, 0 otherwise, ∀ t ∈ T, o ∈ O

Objective
- max Σ_{t∈T} p · produce_t − Σ_{t∈T} Σ_{o∈O} (c_{t,o} · buy_{t,o} + h · store_{t,o})

Constraints
- Initial oil balance: s_0 + buy_{t_1,o} = consume_{t_1,o} + store_{t_1,o}, ∀ o ∈ O
- Multi-period oil balance: store_{t−1,o} + buy_{t,o} = consume_{t,o} + store_{t,o}, ∀ t ∈ T \ {t_1}, o ∈ O
- Terminal inventory target: store_{t_{|T|},o} = s_end, ∀ o ∈ O
- Category refining capacity: Σ_{o∈O_k} consume_{t,o} ≤ C_k, ∀ t ∈ T, k ∈ K
- Lower hardness bound: Σ_{o∈O} η_o · consume_{t,o} − η_min · produce_t ≥ 0, ∀ t ∈ T
- Upper hardness bound: Σ_{o∈O} η_o · consume_{t,o} − η_max · produce_t ≤ 0, ∀ t ∈ T
- Mass conservation: Σ_{o∈O} consume_{t,o} − produce_t = 0, ∀ t ∈ T
- Semicontinuous minimum usage: consume_{t,o} − L · use_{t,o} ≥ 0, ∀ t ∈ T, o ∈ O
- Semicontinuous upper linking: consume_{t,o} − C_{k(o)} · use_{t,o} ≤ 0, ∀ t ∈ T, o ∈ O
- Recipe cardinality: Σ_{o∈O} use_{t,o} ≤ N_max, ∀ t ∈ T
- Logical oil dependencies: use_{t,o_1} − use_{t,o_2} ≤ 0, ∀ t ∈ T, (o_1, o_2) ∈ D
