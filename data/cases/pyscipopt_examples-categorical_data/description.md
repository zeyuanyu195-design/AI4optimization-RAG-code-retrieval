A manager must schedule a team of employees across a set of work shifts. Every shift must be staffed by one employee, and each employee must be assigned to one shift.

Each employee is only available to work a specific subset of the shifts and cannot be assigned to shifts outside their availability. In addition, each employee requires a shift-specific salary payment depending on which shift they work.

Determine an assignment of employees to shifts that covers every shift, assigns every employee to a shift for which they are available, and minimizes total salary expenditure.

Available input files (paths relative to working directory):
- data/employees.csv — list of employees. Columns: employee.
- data/shifts.csv — work shifts and their integer codes. Columns: shift, shift_id.
- data/employee_shifts.csv — availability indicator (1 if available, 0 otherwise) and salary demand for each employee–shift pair. Columns: employee, shift, available, salary_cost.
