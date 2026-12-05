Sets
- T: ordered time periods t ∈ T (data/periods.csv: period), with predecessor lag p = prev(t) for periods after the first
- L: scenarios l ∈ L (data/scenarios.csv: scenario)
- I: candidate fixed-income bonds i ∈ I (data/bonds.csv: bond)
- TB = {t ∈ T : τ_t < H}: periods where one-period borrowing is permitted

Parameters
- H: planning horizon length (data/parameters.csv: horizon)
- s: borrowing spread over the risk-free short rate (data/parameters.csv: spread)
- τ_t: elapsed horizon time at period t (data/periods.csv: tau)
- P_i: initial purchase price per unit face value of bond i (data/bonds.csv: price)
- r_{t,l}: one-period risk-free short rate in period t under scenario l (data/short_rates.csv: short_rate)
- L_{t,l}: liability payout due in period t (τ_t > 0) under scenario l (data/liabilities.csv: liability; 0 if absent)
- F_{t,i,l}: cashflow per unit face value of bond i in period t under scenario l (data/bond_cashflows.csv: cashflow; 0 if absent)

Variables
- v0 ∈ (-∞, +∞), continuous: upfront initial cash investment
- x_i ≥ 0, continuous: face value of bond i purchased initially, ∀ i ∈ I
- surplus_{t,l} ≥ 0, continuous: cash surplus reinvested at period t under scenario l, ∀ t ∈ T, l ∈ L
- borrow_{t,l} ≥ 0, continuous: cash borrowed for one period at period t under scenario l, ∀ t ∈ TB, l ∈ L

Objective
- min v0

Constraints
- Initial cashflow balance (∀ t ∈ T with τ_t = 0, ∀ l ∈ L):
  v0 − Σ_{i∈I} P_i · x_i + borrow_{t,l} · 1_{t∈TB} = surplus_{t,l}
- Subsequent-period cashflow balance (∀ t ∈ T with τ_t > 0, predecessor p = prev(t), ∀ l ∈ L):
  Σ_{i∈I} F_{t,i,l} · x_i + (1 + r_{p,l}) · surplus_{p,l} + borrow_{t,l} · 1_{t∈TB} − surplus_{t,l} − (1 + r_{p,l} + s) · borrow_{p,l} = L_{t,l}
