A facility scheduling manager must assign `N1` employees across `N2` distinct shift patterns. Every employee must be assigned to exactly one shift pattern, and every shift pattern must be covered by at least one assigned employee.

Each shift pattern also has two soft operational target ceilings: a maximum total workload limit and a maximum total labor cost limit. Both the operational workload contributed by an employee and the financial labor cost incurred by that employee depend on the shift pattern to which the employee is assigned. While employee assignment and minimum shift coverage are strict requirements, a shift's total workload or total labor cost may exceed its respective ceiling by incurring an unweighted nonnegative excess violation equal to the amount above the ceiling.

Assign each employee to a shift pattern so that all shift patterns are covered while minimizing the sum of excess workload violations and excess labor cost violations across all shift patterns.

Available input files:
- `data/parameters.csv` — scalar parameters with columns `parameter, value` (`N1` employees, `N2` shift patterns).
- `data/C1.csv` — shift-employee workload matrix with column `ShiftID` (`1..N2`) followed by employee columns `Emp1..EmpN1`.
- `data/C2.csv` — shift-employee labor cost matrix with column `ShiftID` (`1..N2`) followed by employee columns `Emp1..EmpN1`.
- `data/C3.csv` — shift operational ceilings with columns `ShiftID, MaxWorkload, MaxCost`.
