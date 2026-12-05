Sets
- V: chemical species (data/chemicals.csv: chemical)
- A = {v ∈ V : is_available = 1}: initially available raw materials and catalysts (chemicals.csv)
- U = {v ∈ V : is_unavailable = 1}: explicitly unavailable species (chemicals.csv)
- T = {v ∈ V : is_target = 1}: target chemical species to test for synthesizability (chemicals.csv)
- L: logical reaction triples (rx, v, vv) with rule rx, consequent product v ∈ V, and required antecedent vv ∈ V (data/reaction_rules.csv: reaction, product, reactant)
- RXV = {(rx, v) : ∃ vv ∈ V with (rx, v, vv) ∈ L}: active rule–product pairs
- R_{rx,v} = {vv ∈ V : (rx, v, vv) ∈ L}: required antecedent species for rule–product pair (rx, v) ∈ RXV

Parameters
- |R_{rx,v}|: number of antecedent reactants/catalysts in rule–product pair (rx, v) ∈ RXV

Variables
- y_v ∈ {0, 1}, binary: logical presence/synthesizability indicator for chemical species v, ∀ v ∈ V

Objective
- min Σ_{v∈T} y_v

Constraints
- Logical reaction implication: Σ_{vv∈R_{rx,v}} (1 − y_{vv}) ≥ 1 − y_v  (equivalently, y_v − Σ_{vv∈R_{rx,v}} y_{vv} ≥ 1 − |R_{rx,v}|), ∀ (rx, v) ∈ RXV
- Available inputs fixed present: y_v = 1, ∀ v ∈ A
- Unavailable inputs fixed absent: y_v = 0, ∀ v ∈ U
