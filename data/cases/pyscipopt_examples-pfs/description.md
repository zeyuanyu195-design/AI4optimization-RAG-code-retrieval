A manufacturing shop schedules a set of jobs across an ordered series of machines in a permutation flow shop. Every job must visit all machines in the same machine order from the first machine to the last machine, and all machines process the jobs in the identical permutation of sequence positions from first position to last position. Each job has a known nonnegative processing time on each machine, operations are non-preemptive, each machine can process at most one job at a time, and a job at a given sequence position cannot begin on the next machine until it has finished on the preceding machine.

Using a position-assignment formulation, assign exactly one job to each sequence position and determine the nonnegative start and finish times of each sequence position on each machine so as to minimize the overall makespan (the finish time of the last sequence position on the final machine).

Available input files (paths relative to working directory):
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains num_jobs and num_machines.
- data/processing_times.csv — processing duration of each job on each machine. Columns: machine, job, processing_time.
