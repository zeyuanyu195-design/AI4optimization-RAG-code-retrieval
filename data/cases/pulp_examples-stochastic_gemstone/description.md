A hand-tool manufacturer plans two-stage production under uncertain market earnings and assembly labor availability across a discrete set of scenarios. In the first stage (before uncertainty resolves), the firm decides how much raw steel to purchase upfront at a fixed per-unit steel cost.

In the second stage, once a scenario is realized with its known probability, product unit earnings, and available assembly hours, the firm chooses nonnegative continuous production quantities for each tool product. In every scenario, total steel consumed by production cannot exceed the first-stage steel purchased, total molding hours cannot exceed fixed molding capacity, total assembly hours cannot exceed that scenario's assembly capacity, and each product's output cannot exceed its maximum market demand.

Determine the first-stage steel purchase quantity and second-stage scenario production quantities that maximize expected second-stage product earnings minus first-stage steel purchase cost.

Available input files:
- data/products.csv — tool products with columns: product, steel_per_unit, molding_per_unit, assembly_per_unit, max_demand.
- data/scenarios.csv — second-stage scenarios with columns: scenario, probability, assembly_capacity.
- data/scenario_earnings.csv — scenario-specific unit revenues with columns: scenario, product, unit_earnings.
- data/parameters.csv — scalar parameters with columns: parameter, value (contains steel_unit_cost and molding_capacity).
