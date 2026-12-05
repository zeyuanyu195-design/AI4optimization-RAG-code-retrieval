A field-service dispatcher plans daily installation schedules for a fixed crew of workers across several appointment types. Each appointment type has an on-site service duration (in minutes) and a target percentage share of the overall scheduled appointments. Every appointment also incurs a fixed per-appointment commute time (in minutes), so an appointment of a given type consumes its service duration plus the commute time from a worker's workday.

A single worker's feasible daily schedule is any nonnegative integer combination of appointment counts across the appointment types whose total time (including commute time for every appointment) falls within the inclusive acceptable workday load window from minimum load to maximum load. All distinct feasible single-worker daily schedules are enumerated first, and every worker in the crew must be assigned to one of these feasible daily schedules (allowing multiple workers to follow the same schedule template).

For each appointment type, an absolute deviation measures the discrepancy between the total scheduled appointments of that type and its ideal share (target percentage divided by 100) of the grand total of scheduled appointments across all types. Determine integer worker counts assigned to each feasible daily schedule to maximize the grand total number of scheduled appointments minus the sum across all appointment types of their absolute count deviations from ideal shares.

Available input files:
- data/appointment_types.csv — one row per installation appointment type. Columns: type, ideal_ratio_pct, duration_minutes.
- data/parameters.csv — scalar scheduling parameters. Columns: parameter, value (contains load_min, load_max, commute_time, num_workers).
