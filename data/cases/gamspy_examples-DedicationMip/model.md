Sets
- I: candidate bonds (data/bonds.csv: bond)
- T: ordered planning years (data/periods.csv: year), with 0-based year offset τ_t ∈ {0, …, H} where H = |T| − 1, and pre-horizon borrowing subset T_B = {t ∈ T : τ_t < H}

Parameters
- y_0: initial calendar year (data/parameters.csv: now_year)
- Π: par quotation denominator (data/parameters.csv: face_value_par)
- s: borrowing spread over the reinvestment rate (data/parameters.csv: borrowing_spread)
- Q: even-lot face-value multiple (data/parameters.csv: lot_size)
- c_fix, c_var: fixed fee per traded bond and variable cost per unit face value (data/parameters.csv: fixed_cost, variable_cost)
- P_i = price_i / Π, C_i = coupon_i / Π, M_i = maturity_i − y_0: unit price, unit coupon, and maturity offset in years of bond i (data/bonds.csv: price, coupon, maturity)
- L_t, r_t: scheduled liability and reinvestment rate in year t (data/periods.csv: liability, reinvestment_rate)
- F_{t,i} = 𝟙(τ_t = M_i) + C_i · 𝟙(0 < τ_t ≤ M_i): unit ex-coupon cashflow of bond i in year t, ∀ t ∈ T, i ∈ I
- Ȳ_i = ⌈(Σ_{t∈T} L_t) / (P_i · Q)⌉, X̄_i = Q · Ȳ_i: lot upper bound and face-value upper bound for bond i, ∀ i ∈ I

Variables
- 0 ≤ x_i ≤ X̄_i, continuous: face value purchased of bond i, ∀ i ∈ I
- 0 ≤ Y_i ≤ Ȳ_i, integer: number of even lots purchased of bond i, ∀ i ∈ I
- Z_i ∈ {0, 1}, binary: 1 if bond i is included in the portfolio, ∀ i ∈ I
- surplus_t ≥ 0, continuous: cash surplus reinvested at year t, ∀ t ∈ T
- borrow_t ≥ 0, continuous: cash borrowed at year t, ∀ t ∈ T_B
- v0, TransCosts, TotalCost ∈ ℝ, continuous: upfront cash outlay, total transaction cost, and combined total cost

Objective
- min TotalCost

Constraints
- Initial cashflow balance (τ_t = 0): v0 + Σ_{i∈I} (F_{t,i} − P_i) · x_i + borrow_t − surplus_t = 0
- Intermediate cashflow balance (∀ t ∈ T with 0 < τ_t < H, predecessor t−1): Σ_{i∈I} F_{t,i} · x_i + borrow_t + (1 + r_{t−1}) · surplus_{t−1} − surplus_t − (1 + r_{t−1} + s) · borrow_{t−1} = L_t
- Horizon cashflow balance (τ_t = H, predecessor t−1): Σ_{i∈I} F_{t,i} · x_i + (1 + r_{t−1}) · surplus_{t−1} − surplus_t − (1 + r_{t−1} + s) · borrow_{t−1} = L_t
- Even-lot requirement (EvenLot): x_i − Q · Y_i = 0, ∀ i ∈ I
- Trade activation bound (UpBounds): x_i − X̄_i · Z_i ≤ 0, ∀ i ∈ I
- Transaction cost definition (TransDef): TransCosts − Σ_{i∈I} (c_fix · Z_i + c_var · x_i) = 0
- Total cost definition (CostDef): TotalCost − v0 − TransCosts = 0
