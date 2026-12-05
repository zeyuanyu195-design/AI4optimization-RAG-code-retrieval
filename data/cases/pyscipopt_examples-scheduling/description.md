A production scheduler sequences a set of non-preemptive jobs on a single machine. Each job j has a known processing time p_j, an earliest release time r_j before which it cannot start, and a positive priority weight w_j. The machine can process at most one job at any point in time, and once a job begins execution it runs continuously for its full processing duration without interruption.

Using a disjunctive scheduling formulation with big-M constant M = max_{j} r_j + sum_{j} p_j, every ordered pair of distinct jobs (j, k) has a binary precedence variable indicating whether job j precedes job k. For every pair of distinct jobs, exactly one precedes the other, and if job j precedes job k then job k cannot start before job j finishes (s_j + p_j <= s_k, relaxed via M when job k precedes job j).

Determine the start time of each job and the pairwise job ordering so that all release-time and non-overlapping machine constraints are respected while minimizing the total weighted start time sum_{j} w_j * s_j (which differs from total weighted completion time by the fixed constant sum_{j} w_j * p_j).

Available input files:
- data/jobs.csv — single-machine job parameters. Columns: job, processing_time, release_time, weight.
