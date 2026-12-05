Sets
- F: factories (data/factories.csv: factory)
- M: months (data/demand.csv: month)

Parameters
- l_mf, u_mf: minimum / maximum production of factory f in month m when running (factories.csv: min_production, max_production)
- a_mf: fixed cost of running factory f in month m (factories.csv: fixed_cost)
- c_mf: variable cost per unit produced (factories.csv: variable_cost)
- d_m: demand in month m (demand.csv: demand)
- P: penalty per unit of unmet demand (parameters.csv: unmet_demand_penalty_per_unit)

Variables
- z_mf ∈ {0,1}: 1 if factory f runs in month m, ∀ m ∈ M, f ∈ F
- x_mf ∈ ℤ: units produced by factory f in month m, ∀ m ∈ M, f ∈ F
- δ_m ≥ 0, continuous: unmet demand in month m, ∀ m ∈ M

Objective
- min Σ_{m∈M} Σ_{f∈F} (a_mf · z_mf + c_mf · x_mf) + Σ_{m∈M} P · δ_m

Constraints
- Max production: x_mf ≤ u_mf · z_mf, ∀ m ∈ M, f ∈ F
- Min production: x_mf ≥ l_mf · z_mf, ∀ m ∈ M, f ∈ F
- Demand: Σ_{f∈F} x_mf + δ_m = d_m, ∀ m ∈ M
