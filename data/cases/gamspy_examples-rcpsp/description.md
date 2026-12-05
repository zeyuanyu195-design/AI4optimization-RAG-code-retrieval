A project manager schedules a topologically ordered set of jobs over a discrete horizon of ordered time periods subject to finish-to-start precedence relations and per-period renewable resource capacities in order to minimize total project makespan.

The first job in the ordering is a zero-duration dummy supersource and the last job is a zero-duration dummy supersink; all intermediate jobs are actual project activities with nonnegative integer processing durations and per-period demands for each renewable resource while active. Every job is non-preemptive and must finish in exactly one period within its feasible finishing-time window. Periods are indexed by 1-based ordinal positions: the dummy supersource has earliest finishing ordinal 1, each subsequent job's earliest finishing ordinal is the maximum over its predecessors of the predecessor's earliest finishing ordinal plus the job's own duration, and each job's latest finishing ordinal is computed backward from the horizon length as the minimum over its successors of the successor's latest finishing ordinal minus that successor's duration.

For every precedence pair, the predecessor's finishing period ordinal cannot exceed the successor's finishing period ordinal minus the successor's processing duration. An actual job of duration d that finishes at period ordinal tau occupies its required renewable resource units during every period ordinal t satisfying t <= tau <= t + d - 1; in every period and for every renewable resource, total resource usage across all active actual jobs cannot exceed that resource's available per-period capacity.

Because period ordinal 1 represents time zero (completion of the zero-duration supersource), the project makespan equals the finishing period ordinal of the last dummy job minus one. Determine the binary finishing-period schedule that minimizes project makespan.

Available input files:
- data/jobs.csv — topologically ordered jobs (including dummy first and last jobs) and processing durations. Columns: job, duration.
- data/periods.csv — ordered discrete time periods over the scheduling horizon. Columns: period.
- data/resources.csv — renewable resources and per-period available capacities. Columns: resource, capacity.
- data/precedences.csv — direct finish-to-start precedence pairs. Columns: predecessor, successor.
- data/demands.csv — per-period renewable resource units required by each job while active. Columns: job, resource, demand.
