Sets
- T = {1, …, n}: months (data/months.csv: month_index); n = last month
- T^U = {t ∈ T : t < n}: months with credit draws and investments
- T^V = {t ∈ T : t + L ≤ n}: months in which paper may be issued (matures by n)

Parameters
- f_t: net cash flow of month t, thousand \$ (months.csv: net_cash_flow_thousand)
- Ū: credit line limit (parameters.csv: credit_line_limit_thousand)
- r_c: monthly credit interest (parameters.csv: credit_interest_rate_monthly)
- r_p: total paper interest over its term (parameters.csv: paper_interest_rate_total)
- L: paper term in months (parameters.csv: paper_term_months)
- r_i: monthly investment interest (parameters.csv: investment_interest_rate_monthly)

Variables
- 0 ≤ u_t ≤ Ū: credit drawn in month t, ∀ t ∈ T^U
- v_t ≥ 0: commercial paper issued in month t, ∀ t ∈ T^V
- w_t ≥ 0: excess funds invested in month t, ∀ t ∈ T^U
- m free: wealth at the end of month n

Objective
- max m

Constraints (terms whose index lies outside the variable's set are omitted)
- Cash balance, ∀ t ∈ T, t < n: u_t + v_t − w_t − (1 + r_c) · u_{t−1} + (1 + r_i) · w_{t−1} − (1 + r_p) · v_{t−L} = −f_t
- Final month: −m − (1 + r_c) · u_{n−1} + (1 + r_i) · w_{n−1} − (1 + r_p) · v_{n−L} = −f_n
