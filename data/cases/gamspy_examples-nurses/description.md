A hospital schedules nurses across weekly departmental shifts over a seven-day week (`Monday` through `Sunday`) to balance total wage expenditure and workload fairness across nurses.

Each shift occurs on a given day of the week (`Monday` = day 0 through `Sunday` = day 6) with a start hour and an end hour on a 24-hour clock. A shift's absolute weekly start time (in hours from Monday 00:00) is `24 * day_index + start_time`, and its absolute weekly end time is `24 * day_index + end_time` plus 24 hours whenever `start_time >= end_time` (overnight shift). Its duration in hours is the difference between its absolute end time and absolute start time. Two distinct shifts conflict if their time intervals `[wstart, wend)` overlap (without wrapping from Sunday night back to Monday morning); no nurse may be assigned to two conflicting shifts.

Additional staffing and personnel rules apply:
- Shift staffing: every shift must be assigned at least its minimum required number of nurses (the department label and maximum requirement column in the shifts table are descriptive only and do not constrain assignments).
- Vacations: if a nurse has a vacation day on a given weekday, that nurse cannot be assigned to any shift starting on that weekday.
- Pair associations: for every listed pair of associated nurses who prefer to work together, either both nurses are assigned to a shift or neither is, for every shift.
- Pair incompatibilities: for every listed pair of incompatible nurses, at most one of the two may be assigned to any given shift.
- Weekly hours and salary: each nurse's total working hours equal the sum of durations of assigned shifts and cannot exceed the maximum weekly hours limit; each nurse is paid an hourly pay rate (seniority and qualification columns are descriptive only).
- Shift-count fairness: let the theoretical average number of shifts per nurse be the sum of minimum required nurses across all shifts divided by the total number of nurses. Each nurse's number of assigned shifts is decomposed around this average using nonnegative overworked and underworked shift deviations.

Determine the binary nurse-to-shift assignments minimizing total nurse salary cost plus the sum of overworked and underworked shift deviations across all nurses.

Available input files:
- data/shifts.csv — weekly shifts. Columns: shift_id, department (descriptive), day (`Monday`..`Sunday`), start_time, end_time, min_req, max_req (descriptive).
- data/nurses.csv — hospital nurses. Columns: name, seniority (descriptive), qualification (descriptive), pay_rate (hourly wage).
- data/vacations.csv — nurse vacation days. Columns: nurse, day.
- data/associations.csv — nurse pairs required to work identical shifts. Columns: nurse1, nurse2.
- data/incompatibilities.csv — nurse pairs prohibited from working the same shift. Columns: nurse1, nurse2.
- data/parameters.csv — scalar parameters. Columns: parameter, value (max_weekly_hours).
