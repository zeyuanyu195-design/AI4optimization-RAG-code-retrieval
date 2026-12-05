Sets
- E: employees (data/employees.csv: employee)
- S: work shifts (data/shifts.csv: shift)

Parameters
- a_{es} \in \{0, 1\}: 1 if employee e is available to work shift s, 0 otherwise, \forall e \in E,\; s \in S (data/employee_shifts.csv: available)
- c_{es}: salary cost when employee e works shift s, \forall e \in E,\; s \in S (data/employee_shifts.csv: salary_cost)

Variables
- x_{es} \in \{0, 1\}, binary: 1 if employee e is assigned to shift s, \forall e \in E,\; s \in S

Objective
- \min \sum_{e \in E} \sum_{s \in S} c_{es} \cdot x_{es}

Constraints
- Shift coverage: \sum_{e \in E} x_{es} = 1, \forall s \in S
- Single shift per employee: \sum_{s \in S} x_{es} = 1, \forall e \in E
- Shift availability: x_{es} = 0, \forall e \in E,\; \forall s \in S \text{ with } a_{es} = 0
