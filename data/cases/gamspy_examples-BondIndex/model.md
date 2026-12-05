Sets
- J: currencies (data/currencies.csv: currency), with trade-restricted subset J_lim = {j ∈ J : has_trade_limit = 1}
- I: bonds (data/bonds.csv: bond), with unique currency mapping j(i) ∈ J (data/bonds.csv: currency)
- L: end-of-period scenarios (data/scenarios.csv: scenario)

Parameters
- e^0_j: spot exchange rate of currency j today (data/currencies.csv: exchange_rate_0)
- p^0_i, a^0_i, h^0_i: initial clean price, accrued coupon, and face-value holding of bond i (data/bonds.csv: price_0, accrual_0, initial_holding)
- pr_l, r_l, R^idx_l: probability, cash reinvestment factor, and benchmark index return in scenario l (data/scenarios.csv: probability, reinvestment_rate, index_return)
- e^1_{j,l}: scenario l exchange rate of currency j (data/exchange_rates_1.csv: exchange_rate_1)
- p^1_{i,l}, o_{i,l}, a^1_{i,l}: scenario l clean price, outstanding fraction, and coupon accrual of bond i (data/bond_scenarios.csv: price_1, outstanding, accrual_1)
- c^B, c^S, C_inf, ε, u_max, T_lim: buying cost rate, selling cost rate, cash infusion, downside tracking tolerance, max per-bond holding share, and restricted-currency trade limit (data/parameters.csv: buy_transaction_cost, sell_transaction_cost, cash_infusion, eps_tolerance, max_holding_fraction, restricted_currency_trade_limit)
- V_0 = C_inf + Σ_{i∈I} e^0_{j(i)} h^0_i (p^0_i + a^0_i): initial portfolio value in base currency

Variables
- X_i ≥ 0, continuous: face value of bond i bought today (X_i ≤ T_lim / p^0_i if j(i) ∈ J_lim), ∀ i ∈ I
- Y_i ≥ 0, continuous: face value of bond i sold today (Y_i ≤ T_lim / p^0_i if j(i) ∈ J_lim), ∀ i ∈ I
- 0 ≤ Z_i ≤ (u_max · V_0) / (e^0_{j(i)} · p^0_i), continuous: face value of bond i held for the period, ∀ i ∈ I
- Cash ≥ 0, continuous: uninvested base-currency cash held today
- FinalCash_l ≥ 0, continuous: liquidated base-currency portfolio cash in scenario l, ∀ l ∈ L

Objective
- max 1000 · Σ_{l∈L} pr_l · (FinalCash_l / V_0 − 1)

Constraints
- Today's cash balance: Σ_{i∈I} e^0_{j(i)} p^0_i (1 + c^B) X_i − Σ_{i∈I} e^0_{j(i)} p^0_i (1 − c^S) Y_i + Cash = C_inf
- Bond inventory balance: Y_i + Z_i − X_i = h^0_i, ∀ i ∈ I
- Scenario terminal cash: Σ_{i∈I} e^1_{j(i),l} (a^1_{i,l} + o_{i,l} p^1_{i,l} (1 − c^S)) Z_i + r_l · Cash − FinalCash_l = 0, ∀ l ∈ L
- Downside index-tracking floor: FinalCash_l / V_0 ≥ 1 + R^idx_l − ε, ∀ l ∈ L
