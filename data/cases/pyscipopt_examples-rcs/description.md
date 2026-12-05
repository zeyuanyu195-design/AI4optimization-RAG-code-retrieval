A project scheduler assigns start periods to a set of non-preemptive jobs over a discrete planning horizon of T periods subject to precedence relations and renewable resource limits. Each job j has an integer processing duration p_j and must begin in one of its feasible start periods 1, ..., T - p_j + 1 so that it finishes within the horizon; starting job j in period t sets its continuous start-time variable s_j to t - 1 and incurs a completion-time cost equal to t - 1 + p_j. Whenever a precedence pair (j, k) is specified, successor job k cannot start before predecessor job j finishes (s_k - s_j >= p_j).

While executing, a job started in period t' consumes a profile-dependent amount of each renewable resource r at elapsed offset tau = t - t' (for 0 <= tau < p_j). Resource upper bounds are enforced in each period t from period 1 through the latest feasible start period T - p_{j*} + 1 of the last listed job j* in the job table. Determine the job start periods and start times that satisfy all execution, start-time linking, checked-window resource capacity, and precedence constraints while minimizing total completion-time cost across all jobs.

Available input files (paths relative to working directory):
- data/jobs.csv — ordered list of jobs and their integer processing durations. Columns: job, processing_time.
- data/precedences.csv — finish-to-start job precedence pairs. Columns: predecessor, successor.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains horizon_periods.
- data/resource_usage.csv — resource requirement of each job by resource and elapsed offset after start. Columns: job, resource, offset, usage.
- data/resource_limits.csv — period-by-period upper bounds on renewable resource availability. Columns: resource, period, upper_bound.
