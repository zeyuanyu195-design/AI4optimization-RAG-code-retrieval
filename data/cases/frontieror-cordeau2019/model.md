Sets
- I = {0, ..., m - 1}: potential facility locations i (`instance.json`: `num_facilities`)
- J = {0, ..., n - 1}: customers (demand points) j (`instance.json`: `num_customers`)
- I(j) subseteq I: facilities within `radius_of_coverage` able to cover customer j (`instance.json`: `customer_to_facilities_coverage[str(j)]`)

Parameters (from `data/instance.json`)
- mode = `problem_types[0]`: primary problem variant (`"PSCLP"` or `"MCLP"`)
- f_i >= 0: opening cost of facility i in I (`facility_cost[i]`)
- d_j >= 0: demand of customer j in J (`customer_demands[j]`)
- D > 0: minimum required covered demand for PSCLP (`covering_demand_D`)
- B > 0: facility opening budget for MCLP (`budget_B`)

Variables
- y_i in {0, 1}, binary: 1 if facility i in I is opened, 0 otherwise
- 0 <= z_j <= 1, continuous: coverage indicator for customer j in J (integrality relaxed without loss of optimality when y is binary)

Objective
- If mode = `"PSCLP"`, minimize total facility opening cost:
  min sum_{i in I} f_i * y_i
- If mode = `"MCLP"`, maximize total covered customer demand:
  max sum_{j in J} d_j * z_j

Constraints
- Coverage linking: sum_{i in I(j)} y_i - z_j >= 0, for all j in J
- Minimum covered demand (when mode = `"PSCLP"`): sum_{j in J} d_j * z_j >= D
- Opening budget limit (when mode = `"MCLP"`): sum_{i in I} f_i * y_i <= B
