Sets
- I: candidate fixed-income bonds (data/bonds.csv: bond)
- T: ordered planning years (data/periods.csv: year), with 0-based year offset τ_t ∈ {0, …, |T| − 1}

Parameters
- y_0: initial calendar year (data/parameters.csv: now_year)
- Π: par quotation denominator (data/parameters.csv: face_value_par)
- P_i = price_i / Π, C_i = coupon_i / Π, M_i = maturity_i − y_0: unit price, unit annual coupon, and maturity offset in years of bond i (data/bonds.csv: price, coupon, maturity)
- L_t, r_t: scheduled liability and reinvestment rate in year t (data/periods.csv: liability, reinvestment_rate)
- F_{t,i} = 𝟙(τ_t = M_i) + C_i · 𝟙(0 < τ_t ≤ M_i): unit ex-coupon cashflow of bond i in year t, ∀ t ∈ T, i ∈ I

Variables
- x_i ≥ 0, continuous: face value purchased of bond i, ∀ i ∈ I
- surplus_t ≥ 0, continuous: cash surplus reinvested in year t, ∀ t ∈ T
- v0 ∈ ℝ, continuous: upfront cash investment at τ_t = 0

Objective
- min v0

Constraints
- Initial cashflow balance (CashFlowCon, τ_t = 0): v0 + Σ_{i∈I} (F_{t,i} − P_i) · x_i − surplus_t = 0
- Subsequent cashflow balance (CashFlowCon, ∀ t ∈ T with τ_t > 0, predecessor t−1): Σ_{i∈I} F_{t,i} · x_i + (1 + r_{t−1}) · surplus_{t−1} − surplus_t = L_t
