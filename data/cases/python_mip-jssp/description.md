A manufacturing shop schedules a set of multi-operation jobs across a set of dedicated machines so as to minimize the overall completion time (makespan) of all jobs.

Every job must visit every machine once according to its own fixed sequence of technological routing stages, and each operation of a job on a machine requires a known nonnegative processing duration without preemption. All jobs are available at time zero, and start times as well as overall makespan are nonnegative continuous quantities.

Within each job's routing sequence, the start time of the job on the machine assigned to stage s (for every stage after the first) cannot occur before the job finishes processing on the machine assigned to stage s - 1. On every machine, at most one job can be processed at any point in time: for every ordered pair of distinct jobs (j, k) on machine i, binary disjunctive sequencing variables with big-M constant equal to the sum of all operation durations across all jobs and machines enforce that either job j finishes on machine i before job k starts on machine i, or job k finishes on machine i before job j starts on machine i.

The overall makespan must be at least the completion time of every job on the final machine of its routing sequence. Determine the start times of all jobs on all machines and the machine sequencing decisions to minimize the makespan.

Available input files:
- data/processing_times.csv — processing duration of each job on each machine. Columns: job, machine, duration.
- data/machine_routes.csv — ordered machine visitation route of each job by 0-based stage index. Columns: job, stage, machine.
