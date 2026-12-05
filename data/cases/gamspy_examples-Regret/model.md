Sets
- I: investable equity market indices (data/assets.csv: asset)
- L: historical return scenarios (data/scenarios.csv: scenario)

Parameters
- r_{i,l}: periodic net return of asset i in scenario l (data/asset_returns.csv: asset_return)
- P_{i,l} = 1 + r_{i,l}: gross value factor of asset i in scenario l, ∀ i ∈ I, l ∈ L
- pr_l = 1 / |L|: uniform scenario probability, ∀ l ∈ L
- EP_i = Σ_{l∈L} pr_l · P_{i,l}: expected gross value factor of asset i, ∀ i ∈ I
- T_l: target benchmark gross return factor in scenario l (data/scenarios.csv: target_index)
- B: nominal investment budget (data/parameters.csv: budget)
- N_step, k_step: number of frontier intervals and selected frontier step index (data/parameters.csv: num_frontier_steps, frontier_step)
- μ_min = min_{i∈I} EP_i, μ_max = max_{i∈I} EP_i, μ_target = μ_min + k_step · (μ_max − μ_min) / N_step

Variables
- x_i ≥ 0, continuous: monetary holding invested in asset i, ∀ i ∈ I
- Regrets_l ≥ 0, continuous: downside shortfall below the benchmark target value in scenario l, ∀ l ∈ L

Objective
- min Σ_{l∈L} pr_l · Regrets_l

Constraints
- Budget allocation (BudgetCon): Σ_{i∈I} x_i = B
- Expected return floor (ReturnCon): Σ_{i∈I} EP_i · x_i ≥ μ_target · B
- Scenario regret bound (RegretCon): Regrets_l + Σ_{i∈I} P_{i,l} · x_i ≥ T_l · B, ∀ l ∈ L
