Sets
- F: factories (data/factories.csv: factory)
- D: candidate and existing depots (data/depots.csv: depot), with mandatory subset D_must = {d ∈ D : must_open_d = 1} and expandable subset D_exp = {d ∈ D : E_d > 0}
- C: customers (data/customers.csv: customer)
- V = F ∪ D ∪ C: network nodes
- A ⊆ V × V: permitted directed shipping arcs (data/arcs.csv: source, destination)

Parameters
- S_f: maximum supply capacity of factory f in tons (data/factories.csv: supply_tons)
- T_d: base throughput capacity of depot d in tons (data/depots.csv: throughput_tons)
- f_d: fixed cost of opening depot d in USD (data/depots.csv: open_cost)
- g_d: fixed cost saving from closing depot d in USD (data/depots.csv: close_saving)
- E_d: optional throughput expansion of depot d in tons (data/depots.csv: expansion_tons)
- q_d: fixed cost of expanding depot d in USD (data/depots.csv: expansion_cost)
- B_c: demand of customer c in tons (data/customers.csv: demand_tons)
- c_{u,v}: shipping cost in USD per ton on arc (u, v) ∈ A (data/arcs.csv: shipping_cost_per_ton)
- K: maximum number of open depots (data/parameters.csv: max_open_depots)

Variables
- flow_{u,v} ≥ 0, continuous: tons shipped from node u to node v, ∀ (u, v) ∈ A
- open_d ∈ {0, 1}, binary: 1 if depot d is open, 0 if closed, ∀ d ∈ D
- expand_d ∈ {0, 1}, binary: 1 if depot d is expanded, 0 otherwise, ∀ d ∈ D_exp

Objective
- min Σ_{(u,v)∈A} c_{u,v} · flow_{u,v} + Σ_{d∈D} (f_d + g_d) · open_d + Σ_{d∈D_exp} q_d · expand_d − Σ_{d∈D} g_d

Constraints
- Factory supply limit: Σ_{v:(f,v)∈A} flow_{f,v} ≤ S_f, ∀ f ∈ F
- Customer demand satisfaction: Σ_{u:(u,c)∈A} flow_{u,c} = B_c, ∀ c ∈ C
- Depot flow conservation: Σ_{v:(d,v)∈A} flow_{d,v} − Σ_{u:(u,d)∈A} flow_{u,d} = 0, ∀ d ∈ D
- Depot throughput and expansion limit: Σ_{u:(u,d)∈A} flow_{u,d} − T_d · open_d − E_d · expand_d ≤ 0 (with expand_d omitted for d ∉ D_exp), ∀ d ∈ D
- Mandatory open depots: open_d = 1, ∀ d ∈ D_must
- Open depot count limit: Σ_{d∈D} open_d ≤ K
