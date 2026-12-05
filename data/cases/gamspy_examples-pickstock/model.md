Sets
- D: ordered trading dates in appearance order (data/prices.csv: date), cardinality |D|
- S: stock symbols (data/prices.csv: symbol)
- DS ⊆ D: first T_train trading dates of D, where T_train = training_days (data/parameters.csv)

Parameters
- price_{d,s}: closing price of stock s on trading date d (data/prices.csv: price)
- T_train: number of initial training dates (data/parameters.csv: training_days)
- K_max: maximum number of stocks allowed in the tracking portfolio (data/parameters.csv: max_stocks)
- avgprice_s = (1 / |D|) · Σ_{d∈D} price_{d,s}: full-sample mean price of stock s, ∀ s ∈ S
- weight_s = avgprice_s / Σ_{k∈S} avgprice_k: benchmark index weight of stock s, ∀ s ∈ S
- index_d = Σ_{s∈S} weight_s · price_{d,s}: benchmark index level on date d, ∀ d ∈ D

Variables
- p_s ∈ {0, 1}, binary: 1 if stock s is included in the tracking portfolio, ∀ s ∈ S
- w_s ≥ 0, continuous: portfolio weight assigned to stock s, ∀ s ∈ S
- slpos_d ≥ 0, continuous: positive tracking residual on training date d, ∀ d ∈ DS
- slneg_d ≥ 0, continuous: negative tracking residual on training date d, ∀ d ∈ DS

Objective
- min Σ_{d∈DS} (slpos_d + slneg_d)

Constraints
- Index fit on training dates: Σ_{s∈S} price_{d,s} · w_s - slpos_d + slneg_d = index_d, ∀ d ∈ DS
- Activation upper bound: w_s - p_s ≤ 0, ∀ s ∈ S
- Cardinality limit: Σ_{s∈S} p_s ≤ K_max
