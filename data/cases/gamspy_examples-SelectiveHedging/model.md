Sets
- B: international bonds (data/bonds.csv: bond), partitioned by denomination currency curr(i) ∈ E (data/bonds.csv: currency)
- E: currencies {USD, DEM, CHF} (data/currencies.csv: currency)
- S: return scenarios (data/scenarios.csv: scenario)

Parameters
- P^0_i: initial local price of bond i (data/bonds.csv: initial_price)
- P^1_{l,i}: final local price of bond i in scenario l (data/bond_prices.csv: final_price)
- E^0_e: initial USD exchange rate of currency e (data/currencies.csv: initial_exchange_rate)
- E^1_{l,e}: final USD exchange rate of currency e in scenario l (data/exchange_rates.csv: final_exchange_rate)
- f_{DEM}, f_{CHF}: forward currency return rates (data/parameters.csv: usd_dem_forward_rate, usd_chf_forward_rate)
- μ: target expected portfolio return (data/parameters.csv: target_return)
- pr_l = 1 / |S|: uniform probability of scenario l, ∀ l ∈ S
- r^b_{l,i} = (P^1_{l,i} − P^0_i) / P^0_i, r^{fx}_{l,e} = (E^1_{l,e} − E^0_e) / E^0_e
- U_{l,i} = r^b_{l,i} if curr(i) = USD else r^b_{l,i} + r^{fx}_{l,curr(i)}: unhedged USD return of bond i in scenario l
- H_{l,i} = 0 if curr(i) = USD else r^b_{l,i} + f_{curr(i)}: hedged USD return of bond i in scenario l
- EU_i = Σ_{s∈S} pr_s · U_{s,i}, EH_i = Σ_{s∈S} pr_s · H_{s,i}: expected unhedged and hedged returns of bond i

Variables
- h_i ≥ 0, continuous: hedged portfolio weight in bond i, ∀ i ∈ B
- u_i ≥ 0, continuous: unhedged portfolio weight in bond i, ∀ i ∈ B
- y_l ≥ 0, continuous: absolute return deviation from portfolio mean in scenario l, ∀ l ∈ S

Objective
- min Σ_{l∈S} pr_l · y_l

Constraints
- Target expected return (ReturnCon): Σ_{i∈B} (EU_i · u_i + EH_i · h_i) ≥ μ
- Full investment normalization (NormalCon): Σ_{i∈B} (h_i + u_i) = 1
- Upper absolute deviation (yPosDef): y_l − Σ_{i∈B} ((U_{l,i} − EU_i) · u_i + (H_{l,i} − EH_i) · h_i) ≥ 0, ∀ l ∈ S
- Lower absolute deviation (yNegDef): y_l + Σ_{i∈B} ((U_{l,i} − EU_i) · u_i + (H_{l,i} − EH_i) · h_i) ≥ 0, ∀ l ∈ S
