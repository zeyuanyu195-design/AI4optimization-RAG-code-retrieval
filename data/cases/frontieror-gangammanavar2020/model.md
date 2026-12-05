Sets
- I = {0..N−1}: retailer locations i, j (instance.json: N)
- Ω = {0..S−1}: discrete scenarios ω (second_stage.demand_distribution.num_scenarios)

Parameters
- h_i: unit ending-inventory holding cost at retailer i ∈ I (second_stage.holding_costs)
- p_i: unit backlog penalty cost at retailer i ∈ I (second_stage.penalty_costs)
- π_ω: probability of scenario ω ∈ Ω (second_stage.demand_distribution.probabilities)
- d_{ω,i}: realized demand at retailer i ∈ I in scenario ω ∈ Ω (second_stage.demand_distribution.scenarios)
- c_{ω,ij}: realized unit transshipment cost from i to j (i ≠ j) in scenario ω ∈ Ω (scenario_costs.csv: cost)

Variables
- s_i ≥ 0, continuous: first-stage order-up-to stock level at retailer i ∈ I
- f_{ω,i} ≥ 0, continuous: on-hand stock used locally at retailer i in scenario ω ∈ Ω
- e_{ω,i} ≥ 0, continuous: ending inventory at retailer i in scenario ω ∈ Ω
- q_{ω,i} ≥ 0, continuous: post-recourse replenishment quantity at retailer i in scenario ω ∈ Ω
- r_{ω,i} ≥ 0, continuous: unmet-demand backlog at retailer i in scenario ω ∈ Ω
- t_{ω,ij} ≥ 0, continuous: quantity transshipped from retailer i to retailer j (i ≠ j) in scenario ω ∈ Ω

Objective
- Minimize expected second-stage holding, backlog, and transshipment cost:
  min Σ_{ω∈Ω} π_ω · [ Σ_{i∈I} (h_i · e_{ω,i} + p_i · r_{ω,i}) + Σ_{i∈I} Σ_{j∈I: j≠i} c_{ω,ij} · t_{ω,ij} ]

Constraints
- Stock allocation: f_{ω,i} + Σ_{j∈I: j≠i} t_{ω,ij} + e_{ω,i} − s_i = 0, ∀ ω ∈ Ω, i ∈ I
- Demand satisfaction: f_{ω,i} + Σ_{j∈I: j≠i} t_{ω,ji} + r_{ω,i} = d_{ω,i}, ∀ ω ∈ Ω, i ∈ I
- Inventory-replenishment balance: e_{ω,i} + q_{ω,i} − s_i = 0, ∀ ω ∈ Ω, i ∈ I
- System-wide balance: Σ_{i∈I} (r_{ω,i} + q_{ω,i}) = Σ_{i∈I} d_{ω,i}, ∀ ω ∈ Ω
