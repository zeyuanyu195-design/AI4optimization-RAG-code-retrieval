A hospital schedules weekly nurse staffing across departments and shifts to balance total wage expenditure with fair shift distribution among its nursing staff. Each nurse has an hourly pay rate (along with informational seniority and qualification ratings) and cannot work more than a regulated weekly hour limit. Each shift takes place on a given day of the week (`Monday` through `Sunday`, indexed 0 through 6) with a scheduled start hour and end hour on the 24-hour clock and requires at least a minimum number of assigned nurses (`min_req`). From the beginning of the week (`Monday` 00:00), a shift's absolute start hour is `24 * dow + start_time`, its absolute end hour is `24 * dow + end_time` plus 24 if `start_time >= end_time` (spanning midnight), and its duration in hours is the difference between its absolute end and start hours.

Assignments of nurses to shifts must satisfy the following operational and staffing rules:
- Overlapping shifts: two distinct shifts overlap whenever each starts strictly before the other's absolute end hour within the weekly timeline; no nurse may be assigned to both shifts of an overlapping pair.
- Vacations: if a nurse has a scheduled vacation day, that nurse cannot be assigned to any shift starting on that day of the week.
- Nurse associations: certain pairs of nurses prefer to work as a team and must have identical shift assignments on every shift (either both work the shift or neither works it).
- Nurse incompatibilities: certain pairs of nurses cannot work together, so at most one nurse from each incompatible pair may be assigned to any given shift.
- Weekly work time: each nurse's weekly work time equals the total duration of all shifts assigned to that nurse and is bounded above by the maximum weekly work hours.
- Shift coverage: every shift must be staffed by at least its minimum required number of nurses.
- Shift-count fairness: the reference average shift load per nurse is defined as the sum of minimum nurse requirements across all shifts divided by the total number of nurses; each nurse's total assigned shift count is decomposed into this reference average plus nonnegative over-worked minus under-worked shift deviations.

Determine the binary nurse-to-shift assignments, weekly work hours, shift counts, and over/under-worked deviations that minimize total weekly salary cost (each nurse's hourly pay rate multiplied by weekly hours worked) plus the sum of over-worked and under-worked shift deviations across all nurses.

Available input files (paths relative to working directory):
- data/nurses.csv — one row per nurse. Columns: nurse, seniority, qualification, pay_rate.
- data/shifts.csv — one row per shift. Columns: shift_id, department, day, start_time, end_time, min_req, max_req.
- data/vacations.csv — nurse vacation days. Columns: nurse, day.
- data/associations.csv — pairs of nurses who must work identical shifts. Columns: nurse_1, nurse_2.
- data/incompatibilities.csv — pairs of nurses who cannot share any shift. Columns: nurse_1, nurse_2.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_work_time.
