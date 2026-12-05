Sets
- P: tool products (data/products.csv: product)
- S: second-stage scenarios (data/scenarios.csv: scenario)

Parameters
- a^{steel}_i, a^{mold}_i, a^{asm}_i: steel, molding hours, and assembly hours required per unit of product i ∈ P (data/products.csv: steel_per_unit, molding_per_unit, assembly_per_unit)
- U_i: maximum market demand per scenario for product i ∈ P (data/products.csv: max_demand)
- p_s: probability of scenario s ∈ S (data/scenarios.csv: probability)
- K^{asm}_s: assembly hour capacity in scenario s ∈ S (data/scenarios.csv: assembly_capacity)
- r_{s,i}: unit earnings of product i ∈ P in scenario s ∈ S (data/scenario_earnings.csv: unit_earnings)
- c^{steel}: first-stage unit purchase cost of steel (data/parameters.csv: steel_unit_cost)
- K^{mold}: molding hour capacity in every scenario (data/parameters.csv: molding_capacity)

Variables
- y ≥ 0, continuous: first-stage steel quantity purchased
- x_{s,i} ≥ 0, continuous: second-stage quantity of product i produced in scenario s, ∀ s ∈ S, i ∈ P

Objective
- max Σ_{s∈S} Σ_{i∈P} p_s · r_{s,i} · x_{s,i} − c^{steel} · y

Constraints
- Steel availability: Σ_{i∈P} a^{steel}_i · x_{s,i} − y ≤ 0, ∀ s ∈ S
- Molding capacity: Σ_{i∈P} a^{mold}_i · x_{s,i} ≤ K^{mold}, ∀ s ∈ S
- Assembly capacity: Σ_{i∈P} a^{asm}_i · x_{s,i} ≤ K^{asm}_s, ∀ s ∈ S
- Product demand limit: x_{s,i} ≤ U_i, ∀ s ∈ S, i ∈ P
