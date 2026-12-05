Sets
- I: investable equity market indices (data/assets.csv: asset)
- L: historical return scenarios (data/scenarios.csv: scenario)

Parameters
- r_{i,l}: periodic net return of asset i in scenario l (data/asset_returns.csv: asset_return)
- P_{i,l} = 1 + r_{i,l}: gross return factor of asset i in scenario l, ∀ i ∈ I, l ∈ L
- T_l: target benchmark gross return factor in scenario l (data/scenarios.csv: target_index)
- pr_l = 1 / |L|: equal probability of scenario l, ∀ l ∈ L
- B: nominal investment budget (data/parameters.csv: budget)
- Ω: upper bound on expected downside shortfall (data/parameters.csv: omega)
- x_min, x_max: lower and upper liquidity bounds on each asset holding (data/parameters.csv: min_holding, max_holding)

Variables
- x_i ∈ [x_min, x_max], continuous: monetary holding in asset i, ∀ i ∈ I
- yPos_l ≥ 0, continuous: upside portfolio excess above the target benchmark in scenario l, ∀ l ∈ L
- yNeg_l ≥ 0, continuous: downside portfolio shortfall below the target benchmark in scenario l, ∀ l ∈ L

Objective
- max Σ_{l∈L} pr_l · yPos_l

Constraints
- Budget balance (BudgetCon): Σ_{i∈I} x_i = B
- Expected downside bound (PutCon): Σ_{l∈L} pr_l · yNeg_l ≤ Ω
- Scenario benchmark deviation (TargetDevDef): Σ_{i∈I} (P_{i,l} − T_l) · x_i − yPos_l + yNeg_l = 0, ∀ l ∈ L
