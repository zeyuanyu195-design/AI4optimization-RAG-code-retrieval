Sets
- B: candidate bonds (data/bonds.csv: bond)
- G = {b ∈ B : in_group = 1}: designated bond subgroup (data/bonds.csv: in_group)

Parameters
- q_b: numerical credit-rating score of bond b (data/bonds.csv: rating)
- m_b: maturity of bond b in years (data/bonds.csv: maturity)
- y_b: pre-tax annual percentage yield of bond b (data/bonds.csv: yield_pct)
- τ_b: tax rate on yield of bond b (data/bonds.csv: tax_rate)
- r_b = (y_b / 100) · (1 − τ_b): net after-tax return rate per unit invested in bond b (derived)
- g_min: minimum total investment in subgroup G (data/parameters.csv: min_group_investment)
- q_max: maximum portfolio-average rating score (data/parameters.csv: max_avg_rating)
- m_max: maximum portfolio-average maturity (data/parameters.csv: max_avg_maturity)
- I_max: upper bound on total portfolio investment (data/parameters.csv: max_total_investment)

Variables
- investment_b ≥ 0, continuous: capital invested in bond b, ∀ b ∈ B
- tinvest ≤ I_max (free below), continuous: total capital invested across all bonds

Objective
- max Σ_{b∈B} r_b · investment_b

Constraints
- Subgroup floor: Σ_{b∈G} investment_b ≥ g_min
- Average rating limit: Σ_{b∈B} q_b · investment_b − q_max · tinvest ≤ 0
- Average maturity limit: Σ_{b∈B} m_b · investment_b − m_max · tinvest ≤ 0
- Total investment definition: tinvest − Σ_{b∈B} investment_b = 0
