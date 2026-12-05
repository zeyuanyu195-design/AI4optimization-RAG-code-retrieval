Sets
- I: power plant types (data/plants.csv: plant)
- J: operating modes (data/modes.csv: mode)
- S: demand scenarios (data/scenarios.csv: scenario)

Parameters
- c_i: unit capacity investment cost of plant i (plants.csv: investment_cost)
- u_j ∈ {0,1}: uncertainty indicator for mode j (modes.csv: is_uncertain)
- d^0_j: base demand for deterministic mode j (modes.csv: base_demand)
- π_s: probability of scenario s (scenarios.csv: probability)
- d^{unc}_s: uncertain-mode demand in scenario s (scenarios.csv: uncertain_demand)
- ds_{j,s} = d^{unc}_s if u_j = 1 else d^0_j: electricity demand in mode j under scenario s, ∀ j ∈ J, s ∈ S
- f_{i,j}: unit operating cost of plant i in mode j (operating_costs.csv: operating_cost)
- m: minimum required total installed capacity (parameters.csv: min_installed_capacity)
- b: investment budget limit (parameters.csv: budget_limit)

Variables
- x_i ≥ 0, continuous: installed capacity of plant i, ∀ i ∈ I
- ys_{i,j,s} ≥ 0, continuous: operating level of plant i in mode j under scenario s, ∀ i ∈ I, j ∈ J, s ∈ S

Objective
- min Σ_{i∈I} c_i x_i + Σ_{i∈I} Σ_{j∈J} Σ_{s∈S} π_s f_{i,j} ys_{i,j,s}

Constraints
- Minimum installed capacity: Σ_{i∈I} x_i ≥ m
- Investment budget: Σ_{i∈I} c_i x_i ≤ b
- Plant capacity per scenario: Σ_{j∈J} ys_{i,j,s} − x_i ≤ 0, ∀ i ∈ I, s ∈ S
- Mode demand per scenario: Σ_{i∈I} ys_{i,j,s} ≥ ds_{j,s}, ∀ j ∈ J, s ∈ S
