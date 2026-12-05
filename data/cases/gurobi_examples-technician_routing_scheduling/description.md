A field-service company must schedule one working day for its technicians. Each technician starts and ends the day at a home depot, has a daily working-time capacity (minutes, covering both job processing and driving), and is qualified for certain job types only. Each job type has a priority weight and a processing duration. Each customer, located in some town, requests one job and specifies a time window during which service should start and a due time by which the job should be finished. Travel times between towns are symmetric. All service start times lie between zero and a time horizon.

Each customer job must either be assigned to exactly one qualified technician or be declared unfilled. A technician who is used drives a single tour from his own depot through the towns of his assigned customers and back to the same depot; he can never enter or leave another depot. The technician's total job durations plus driving times may not exceed his capacity. If a technician travels directly from customer i's town to customer j's town (or from a depot to customer j), service at j cannot start before service at i starts plus i's duration plus the travel time (or before the depot departure time plus the travel time). Starting before the window opens or after it closes is allowed but the deviation is penalized, and finishing after the due time creates lateness.

Minimize the priority-weighted total of: lateness minutes, plus time-window deviations charged at a fraction of the unfilled-job penalty per minute, plus the unfilled-job penalty for each job left unfilled.

Available input files (paths relative to working directory):
- data/technicians.csv — Columns: technician, capacity_min, depot.
- data/job_types.csv — Columns: job_type, priority, duration_min.
- data/qualifications.csv — one row per (technician, job type) the technician can perform. Columns: technician, job_type.
- data/customers.csv — Columns: customer, location, job_type, window_start, window_end, due_time (minutes).
- data/travel_times.csv — one row per unordered town pair. Columns: location_a, location_b, travel_min.
- data/parameters.csv — Columns: parameter, value. Contains time_horizon_min, unfilled_job_penalty, time_window_penalty_fraction.
