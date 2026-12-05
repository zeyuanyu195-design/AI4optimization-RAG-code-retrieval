Sets
- O: prospective customers (data/customers.csv: customer_id)
- P: financial products (data/products.csv: product)
- C: outreach channels (data/channels.csv: channel)

Parameters
- p1_o, p2_o ∈ P: first and second scored products for customer o (data/customers.csv: product_1, product_2)
- γ1_o, γ2_o: response confidence for p1_o and p2_o of customer o (data/customers.csv: confidence_1, confidence_2)
- v_p: unit value of product p (data/products.csv: value)
- s_p: maximum offer share of product p (data/products.csv: max_offer_share)
- κ_c: per-offer outreach cost of channel c (data/channels.csv: cost)
- φ_c: effectiveness factor of channel c (data/channels.csv: factor)
- B_max: total available campaign budget (data/parameters.csv: available_budget)
- r_{o,p,c} = v_p · φ_c · (γ1_o · I[p = p1_o] + γ2_o · I[p = p2_o]): expected revenue of offering product p to customer o via channel c

Variables
- x_{o,p,c} ∈ {0, 1}, binary: 1 if customer o is offered product p via channel c, ∀ o ∈ O, p ∈ P, c ∈ C
- n ≥ 0, integer: total number of offers made across the campaign
- b_p ≥ 0, continuous: campaign expenditure on product p, ∀ p ∈ P
- b ≥ 0, continuous: total campaign expenditure

Objective
- max Σ_{o∈O} Σ_{p∈P} Σ_{c∈C} r_{o,p,c} · x_{o,p,c}

Constraints
- Single offer per customer: Σ_{p∈P} Σ_{c∈C} x_{o,p,c} ≤ 1, ∀ o ∈ O
- Total offers accounting: n − Σ_{o∈O} Σ_{p∈P} Σ_{c∈C} x_{o,p,c} = 0
- Product expenditure accounting: b_p − Σ_{o∈O} Σ_{c∈C} κ_c · x_{o,p,c} = 0, ∀ p ∈ P
- Total expenditure accounting: b − Σ_{p∈P} b_p = 0
- Product offer-share balance: Σ_{o∈O} Σ_{c∈C} x_{o,p,c} − s_p · n ≤ 0, ∀ p ∈ P
- Campaign budget limit: b ≤ B_max
