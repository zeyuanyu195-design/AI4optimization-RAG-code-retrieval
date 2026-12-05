Sets
- T: ordered time stages t ∈ T (data/periods.csv: period), with initial stage t_0, terminal stage t_end, non-terminal subset T_buy = T \ {t_end}, post-initial subset T_sell = T \ {t_0}, and predecessor p = prev(t)
- I: tradable assets i ∈ I (data/assets.csv: asset)
- L: ordered scenarios l ∈ L (data/scenarios.csv: scenario), with stage-1 branch label b_l (stage1_branch)

Parameters
- C_0, c_tx, R_target, ε: initial cash endowment, proportional sale transaction cost, target asset-liability ratio, and downside tolerance (data/parameters.csv: initial_cash, prop_cost, target_ratio, eps_tolerance)
- FL_l: final annuity liability in scenario l (data/scenarios.csv: final_liability)
- rc_{t,l}, D_{t,l}: gross cash yield and lapse liability in stage t, scenario l (data/stage_scenarios.csv: cash_yield, liability)
- y_{i,t,l}: gross return multiplier of asset i held from stage t ∈ T_buy into the next stage in scenario l (data/asset_yields.csv: asset_yield)

Variables
- buy_{t,i,l} ≥ 0, continuous: amount of asset i purchased at stage t ∈ T_buy in scenario l, ∀ t ∈ T_buy, i ∈ I, l ∈ L
- hold_{t,i,l} ≥ 0, continuous: amount of asset i held after rebalancing at stage t ∈ T_buy in scenario l, ∀ t ∈ T_buy, i ∈ I, l ∈ L
- sell_{t,i,l} ≥ 0, continuous: amount of asset i sold at stage t ∈ T_sell in scenario l, ∀ t ∈ T_sell, i ∈ I, l ∈ L
- cash_{t,l} ≥ 0, continuous: risk-free cash held at stage t in scenario l, ∀ t ∈ T, l ∈ L
- wealth_l ∈ (-∞, +∞), continuous: terminal asset-to-liability wealth ratio in scenario l, ∀ l ∈ L

Objective
- max (1 / |L|) · Σ_{l∈L} wealth_l

Constraints
- Asset inventory balance:
  buy_{t,i,l} · 1_{t∈T_buy} + y_{i,p,l} · hold_{p,i,l} · 1_{t∈T_sell} − sell_{t,i,l} · 1_{t∈T_sell} − hold_{t,i,l} · 1_{t∈T_buy} = 0, ∀ t ∈ T, i ∈ I, l ∈ L
- Cash inventory balance:
  (1 − c_tx) · Σ_{i∈I} sell_{t,i,l} · 1_{t∈T_sell} + rc_{p,l} · cash_{p,l} · 1_{t∈T_sell} − Σ_{i∈I} buy_{t,i,l} · 1_{t∈T_buy} − cash_{t,l} = D_{t,l} − C_0 · 1_{t=t_0}, ∀ t ∈ T, l ∈ L
- Stage-0 non-anticipativity: hold_{t_0,i,l_k} − hold_{t_0,i,l_{k+1}} = 0, ∀ i ∈ I, consecutive scenarios (l_k, l_{k+1}) in L
- Stage-1 non-anticipativity: hold_{t_1,i,l_k} − hold_{t_1,i,l_{k+1}} = 0, ∀ i ∈ I, consecutive scenarios (l_k, l_{k+1}) in L with b_{l_k} = b_{l_{k+1}}
- Terminal wealth ratio definition: wealth_l − cash_{t_end,l} / FL_l = 0, ∀ l ∈ L
- Downside wealth-ratio floor: wealth_l ≥ R_target − ε, ∀ l ∈ L
