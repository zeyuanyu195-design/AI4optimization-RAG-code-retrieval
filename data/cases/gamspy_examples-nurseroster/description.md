A hospital ward schedules its senior and junior nurses across daily shifts over a multi-week planning horizon to meet staffing requirements while minimizing soft-rule violation penalties.

Every shift on every day of every week must be staffed by at least the required number of nurses for that day-of-week and shift type. A nurse may work at most one shift per day, and each nurse's total working days across the entire horizon must lie between the minimum and maximum allowed working days. A nurse is considered to work a weekend in a given week if and only if the nurse works on Saturday (`sat`), Sunday (`sun`), or both in that week; each nurse may work at most the maximum allowed number of weekends across the horizon.

Three soft roster quality rules may be violated at per-occurrence penalty costs:
1. Complete weekends: in each week, a nurse should work either both weekend days (`sat` and `sun`) or neither; working exactly one of the two weekend days incurs the incomplete-weekend penalty cost.
2. No night shift before a free weekend: if a nurse works the `night` shift on Friday (`fri`) in a week where the nurse does not work that weekend (neither `sat` nor `sun`), the night-before-free-weekend penalty cost is incurred.
3. Senior supervision: whenever a junior nurse works a shift on a given week and day, at least one senior nurse should also be assigned to that same shift; each junior shift worked without any senior nurse on duty incurs the unsupervised-shift penalty cost.

Determine the binary nurse-to-shift roster minimizing total soft-constraint penalty cost.

Available input files:
- data/nurses.csv — ward nurses and seniority classification. Columns: nurse, role (`senior` or `junior`).
- data/weeks.csv — planning weeks. Columns: week.
- data/days.csv — days of the week. Columns: day.
- data/shifts.csv — daily shift types. Columns: shift.
- data/demand.csv — staffing requirements by day of week and shift. Columns: day, shift, required_nurses.
- data/parameters.csv — scalar bounds and penalty weights. Columns: parameter, value (min_days, max_days, max_weekends, cost_incomplete, cost_night, cost_unsupervised).
