Sets
- J: broad asset classes (data/broad_classes.csv: broad_class)
- I: individual securities (data/assets.csv: asset), partitioned into broad-class subsets M_j = {i ∈ I : class(i) = j} for j ∈ J (data/assets.csv: broad_class)
- L: return scenarios (data/scenarios.csv: scenario)

Parameters
- u_i: raw weight of security i (data/assets.csv: raw_weight)
- w_i = u_i / (Σ_{k∈I} u_k): normalized index weight of security i, ∀ i ∈ I
- W_j = Σ_{i∈M_j} w_i: broad weight of asset class j, ∀ j ∈ J
- R_{i,l}: return of security i in scenario l (data/asset_returns.csv: asset_return; 0 if unlisted)
- B_{j,l} = Σ_{i∈M_j} w_i · R_{i,l}: broad asset class j return contribution in scenario l, ∀ j ∈ J, l ∈ L
- I_l = Σ_{j∈J} W_j · B_{j,l}: benchmark index return in scenario l, ∀ l ∈ L
- pr_l = 1 / |L|: equal probability of scenario l, ∀ l ∈ L
- W_tot, ε: total portfolio allocation weight and downside tracking tolerance (data/parameters.csv: current_weight, eps_tolerance)

Variables
- x_i ≥ 0, continuous: portfolio fraction invested in security i, ∀ i ∈ I
- PortRet_l ∈ (−∞, +∞), continuous: portfolio return in scenario l, ∀ l ∈ L

Objective
- max Σ_{l∈L} pr_l · PortRet_l

Constraints
- Portfolio normalization: Σ_{i∈I} x_i = W_tot
- Scenario portfolio return definition: PortRet_l − Σ_{i∈I} R_{i,l} · x_i = 0, ∀ l ∈ L
- Downside tracking floor: PortRet_l ≥ I_l − ε, ∀ l ∈ L
