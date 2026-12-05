A service provider selects potential facility locations `I = {0, ..., m - 1}` to open in order to cover demand points (customers) `J = {0, ..., n - 1}`. Each facility `i in I` has a nonnegative opening cost `f_i`, and each customer `j in J` has a nonnegative demand `d_j`. A facility covers a customer whenever their Euclidean distance does not exceed `radius_of_coverage`, inducing for each customer `j` the precomputed neighborhood `I(j) subseteq I` of facilities able to cover `j`. A customer counts as covered if at least one facility in `I(j)` is opened; because facility-opening decisions are binary and demands are nonnegative, each customer coverage indicator `z_j` can be relaxed to the continuous interval `[0, 1]` without loss of optimality.

Two covering location variants share the same input structure, and the first entry of `problem_types` (`problem_types[0]`) specifies which variant to optimize:
- **Partial Set Covering Location Problem (`PSCLP`)**: Minimize total facility opening cost while ensuring that total covered customer demand is at least the threshold `covering_demand_D`.
- **Maximal Covering Location Problem (`MCLP`)**: Maximize total covered customer demand subject to total facility opening cost not exceeding `budget_B`.

In both variants, customer `j` can be covered (`z_j`) up to at most the number of opened facilities in `I(j)` (`sum_{i in I(j)} y_i >= z_j`).

Available input files:
- `data/instance.json`: `problem_types` (ordered list whose first element selects `"PSCLP"` or `"MCLP"`), `num_facilities`, `num_customers`, `facility_cost` (`f_i`), `customer_demands` (`d_j`), `covering_demand_D` (`D`), `budget_B` (`B`), `radius_of_coverage`, `facility_coordinates`, `customer_coordinates`, `customer_to_facilities_coverage` (mapping string customer index `"j"` to list `I(j)`), and `facility_to_customers_coverage`.
