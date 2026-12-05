A project planner schedules a set of non-preemptive project jobs—beginning with a zero-duration dummy start job and ending with a zero-duration dummy terminal job—over discrete time periods so as to minimize overall project makespan subject to finish-to-start precedence relationships and renewable resource capacities.

Each job has a known nonnegative integer duration and requires a constant number of units of each renewable resource during every discrete period in which it is active. The scheduling horizon consists of 0-based discrete time periods `0, 1, ..., H - 1`, where `H` equals the sum of durations across all jobs. Every job must be assigned exactly one start period within this horizon.

A job of duration `p_j` that begins at period `t_2` is active during periods `t_2, t_2 + 1, ..., t_2 + p_j - 1`; equivalently, at period `t`, job `j` is active if its start period `t_2` lies in `[max(0, t - p_j + 1), t]`. In every period and for every renewable resource, total resource usage summed across all active jobs cannot exceed that resource's per-period capacity. For each direct precedence pair `(j, s)`, successor job `s` cannot start before predecessor job `j` has completed (`start_s - start_j >= p_j`).

The project makespan equals the start period of the final dummy terminal job. Determine the binary start-period assignments for all jobs that satisfy all precedence and resource limits while minimizing makespan.

Available input files:
- data/jobs.csv — ordered project jobs (including dummy first and last jobs) and durations. Columns: job, duration.
- data/resources.csv — renewable resources and available per-period capacities. Columns: resource, capacity.
- data/resource_usage.csv — per-period renewable resource requirement of each job while active. Columns: job, resource, usage.
- data/precedences.csv — finish-to-start precedence pairs `(predecessor, successor)`. Columns: predecessor, successor.
