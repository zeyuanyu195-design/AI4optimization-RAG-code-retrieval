Sets
- F: factories (data/factories.csv: factory)
- D: transshipment depots (data/depots.csv: depot)
- C: customers (data/customers.csv: customer)
- V = F ∪ D ∪ C: network nodes
- A ⊆ V × V: permitted directed shipping arcs (data/arcs.csv: source, destination)

Parameters
- S_f: maximum supply capacity of factory f in tons (data/factories.csv: supply_tons)
- T_d: maximum throughput capacity of depot d in tons (data/depots.csv: throughput_tons)
- B_c: demand of customer c in tons (data/customers.csv: demand_tons)
- c_{u,v}: shipping cost in USD per ton on arc (u, v) ∈ A (data/arcs.csv: shipping_cost_per_ton)

Variables
- flow_{u,v} ≥ 0, continuous: tons shipped from node u to node v, ∀ (u, v) ∈ A

Objective
- min Σ_{(u,v)∈A} c_{u,v} · flow_{u,v}

Constraints
- Factory supply limit: Σ_{v:(f,v)∈A} flow_{f,v} ≤ S_f, ∀ f ∈ F
- Customer demand satisfaction: Σ_{u:(u,c)∈A} flow_{u,c} = B_c, ∀ c ∈ C
- Depot flow conservation: Σ_{v:(d,v)∈A} flow_{d,v} − Σ_{u:(u,d)∈A} flow_{u,d} = 0, ∀ d ∈ D
- Depot throughput limit: Σ_{u:(u,d)∈A} flow_{u,d} ≤ T_d, ∀ d ∈ D
