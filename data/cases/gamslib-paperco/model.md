Sets
- L: log suppliers (data/log_suppliers.csv: supplier)
- W: intermediate wood products (data/wood_products.csv: wood_product)
- P: pulp types (data/pulp_types.csv: pulp_type)
- Q: finished paper types (data/paper_types.csv: paper_type)

Parameters
- pc_w: unit wood-product price for wood product w (wood_products.csv: wood_price)
- pp_p: market trading price per ton of pulp type p (pulp_types.csv: pulp_price)
- s_max_p: maximum external sales of pulp type p in tons (pulp_types.csv: max_sales)
- b_max_p: maximum external purchases of pulp type p in tons (pulp_types.csv: max_purchase)
- pq_q: unit sales price per ton of paper type q (paper_types.csv: sales_price)
- q_min_q, q_max_q: lower and upper bounds on production/sales of paper type q in tons (paper_types.csv: min_sales, max_sales)
- ap_{w,p}: tons of wood product w required per ton of pulp type p produced (wood_to_pulp.csv: input_req)
- cw_{w,p}: unit shipment cost of wood product w to pulp type p (wood_to_pulp.csv: shipment_cost)
- aq_{p,q}: tons of pulp type p required per ton of paper type q produced (pulp_to_paper.csv: input_req)
- cp_{p,q}: unit shipment cost of pulp type p to paper type q (pulp_to_paper.csv: shipment_cost)
- plog: purchase price per ton of logs (parameters.csv: log_price)
- γ: usable wood-product yield per ton of logs purchased (parameters.csv: log_yield)

Variables
- logs_l ≥ 0, continuous: tons of logs purchased from supplier l, ∀ l ∈ L
- xw_{w,p} ≥ 0, continuous: tons of wood product w shipped to pulp type p, ∀ w ∈ W, p ∈ P
- pulp_p ≥ 0, continuous: tons of pulp type p produced internally, ∀ p ∈ P
- xp_{p,q} ≥ 0, continuous: tons of pulp type p shipped to paper type q, ∀ p ∈ P, q ∈ Q
- q_min_q ≤ paper_q ≤ q_max_q, continuous: tons of paper type q produced and sold, ∀ q ∈ Q
- 0 ≤ sales_p ≤ s_max_p, continuous: tons of pulp type p sold externally, ∀ p ∈ P
- 0 ≤ purchase_p ≤ b_max_p, continuous: tons of pulp type p purchased externally, ∀ p ∈ P

Objective
- max Σ_{p∈P} pp_p · sales_p + Σ_{q∈Q} pq_q · paper_q − Σ_{l∈L} plog · logs_l − Σ_{p∈P} Σ_{q∈Q} cp_{p,q} · xp_{p,q} − Σ_{w∈W} Σ_{p∈P} (cw_{w,p} + pc_w) · xw_{w,p} − Σ_{p∈P} pp_p · purchase_p

Constraints
- Log conversion balance: γ · Σ_{l∈L} logs_l − Σ_{w∈W} Σ_{p∈P} xw_{w,p} = 0
- Wood-to-pulp recipe balance: xw_{w,p} − ap_{w,p} · pulp_p = 0, ∀ w ∈ W, p ∈ P
- Pulp material balance: Σ_{q∈Q} xp_{p,q} − purchase_p + sales_p − pulp_p = 0, ∀ p ∈ P
- Pulp-to-paper recipe balance: xp_{p,q} − aq_{p,q} · paper_q = 0, ∀ p ∈ P, q ∈ Q
