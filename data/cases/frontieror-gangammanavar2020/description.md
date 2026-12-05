A retail distribution network consists of `N` nonidentical retailer locations (`0, ..., N - 1`). Before uncertain demands and transshipment costs are realized, a central planner chooses a nonnegative first-stage order-up-to stock level for each retailer at zero direct first-stage procurement cost.

Uncertainty is represented by a finite discrete set of scenarios, each with a known occurrence probability, a vector of realized customer demands across all `N` retailers, and realized directed unit transshipment costs between distinct retailers `i != j`. Each retailer `i` also has a unit inventory holding cost and a unit backlog penalty cost.

In each scenario, after demands and transshipment costs are observed, the planner determines nonnegative recourse quantities for every retailer `i`: on-hand stock used locally to serve demand at `i`, ending inventory remaining at `i`, replenishment quantity needed to restore stock at `i` back to its order-up-to level, and unmet-demand backlog at `i`, together with nonnegative transshipment quantities shipped from retailer `i` to retailer `j` (`i != j`). Four balance conditions hold in every scenario:
- Stock allocation at each retailer `i`: local stock use plus total outbound transshipments from `i` plus ending inventory equals `i`'s first-stage order-up-to stock level.
- Demand satisfaction at each retailer `i`: local stock use plus total inbound transshipments into `i` plus backlog equals `i`'s realized scenario demand.
- Inventory-replenishment balance at each retailer `i`: ending inventory plus replenishment quantity equals `i`'s order-up-to stock level.
- System-wide balance: the sum of backlogs and replenishment quantities across all retailers equals total realized demand across all retailers.

Choose the first-stage order-up-to levels and scenario recourse actions to minimize probability-weighted expected holding, backlog penalty, and transshipment costs across all scenarios.

Available input files:
- data/instance.json: `N`, `second_stage.holding_costs`, `second_stage.penalty_costs`, and `second_stage.demand_distribution` (`num_scenarios`, `scenarios`, `probabilities`).
- data/scenario_costs.csv: realized per-scenario directed transshipment costs (`scenario`, `from_retailer`, `to_retailer`, `cost`).
