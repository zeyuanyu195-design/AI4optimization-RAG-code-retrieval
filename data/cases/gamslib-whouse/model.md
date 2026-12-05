Sets
- T: ordered time quarters (data/quarters.csv: quarter), indexed h = 0, …, |T|−1

Parameters
- p_t: commodity unit buying and selling price in quarter t ($/unit, data/quarters.csv: price)
- i_t: initial stock inflow in quarter t (units, data/quarters.csv: initial_stock)
- c_s: quarterly storage cost per unit stored ($/unit, data/parameters.csv: storage_cost)
- K: warehouse stocking capacity (units, data/parameters.csv: storage_capacity)

Variables
- 0 ≤ stock_t ≤ K, continuous: ending stock stored in quarter t, ∀ t ∈ T
- sell_t ≥ 0, continuous: units sold in quarter t, ∀ t ∈ T
- buy_t ≥ 0, continuous: units bought in quarter t, ∀ t ∈ T

Objective
- min Σ_{t∈T} [p_t · (buy_t − sell_t) + c_s · stock_t]

Constraints
- Quarterly stock balance: stock_{T[h]} − (stock_{T[h−1]} if h > 0 else 0) − buy_{T[h]} + sell_{T[h]} = i_{T[h]}, ∀ h ∈ {0, …, |T|−1}
