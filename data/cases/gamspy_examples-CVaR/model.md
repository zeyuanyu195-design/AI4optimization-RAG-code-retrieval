Sets
- I: candidate financial assets (data/assets.csv: asset)
- L: discrete return scenarios (data/scenarios.csv: scenario)

Parameters
- B: nominal investment budget (data/parameters.csv: budget)
- α: tail confidence level in (0, 1) (data/parameters.csv: alpha)
- φ ∈ {1, 2, 3}: loss definition mode selector (data/parameters.csv: loss_flag)
- K: number of efficient-frontier intervals (data/parameters.csv: frontier_intervals)
- s: selected frontier step index (data/parameters.csv: frontier_step)
- T_l: target benchmark gross return in scenario l (data/scenarios.csv: target_index)
- r_{i,l}: net return rate of asset i in scenario l (data/asset_returns.csv: return_rate)
- p_l = 1 / |L|: uniform probability of scenario l, ∀ l ∈ L
- P_{i,l} = 1 + r_{i,l}: gross payoff per unit invested in asset i under scenario l, ∀ i ∈ I, l ∈ L
- EP_i = Σ_{l∈L} p_l · P_{i,l}: expected gross payoff of asset i, ∀ i ∈ I
- μ_min = min_{i∈I} EP_i, μ_max = max_{i∈I} EP_i, μ_target = μ_min + s · (μ_max − μ_min) / K: target portfolio gross return

Variables
- x_i ≥ 0, continuous: monetary amount invested in asset i, ∀ i ∈ I
- VaRDev_l ≥ 0, continuous: excess loss above VaR in scenario l, ∀ l ∈ L
- VaR ∈ ℝ, continuous: Value-at-Risk threshold
- Losses_l ∈ ℝ, continuous: portfolio loss in scenario l, ∀ l ∈ L

Objective
- min VaR + (1 / (1 − α)) · Σ_{l∈L} p_l · VaRDev_l

Constraints
- Budget allocation (BudgetCon): Σ_{i∈I} x_i = B
- Target expected return (ReturnCon): Σ_{i∈I} EP_i · x_i ≥ μ_target · B
- Scenario loss definition (LossDef), ∀ l ∈ L:
  - if φ = 1: Losses_l + Σ_{i∈I} P_{i,l} · x_i = B
  - if φ = 2: Losses_l + Σ_{i∈I} P_{i,l} · x_i = T_l · B
  - if φ = 3: Losses_l − Σ_{i∈I} (EP_i − P_{i,l}) · x_i = 0
- VaR excess deviation bound (VaRDevCon): VaRDev_l − Losses_l + VaR ≥ 0, ∀ l ∈ L
