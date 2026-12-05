A multi-stage production shop must schedule an ordered set of jobs across an ordered sequence of processing stages to minimize the overall makespan (the completion time of the last job). Every job visits its required stages in strictly increasing stage order under a zero-wait transfer policy: once a job begins at its start time, it moves immediately from each stage to the next without intermediate waiting, spending zero time at stages it does not require. Consequently, a job's arrival time at any stage equals its job start time plus the sum of its processing durations on all earlier stages, and its total completion time equals its job start time plus the sum of its durations across all stages.

No stage can process two jobs simultaneously. For every pair of distinct jobs that both have strictly positive processing duration on the same stage, one job must completely finish on that stage before the other job arrives at that stage. Formulate this disjunctive zero-wait scheduling problem as a mixed-integer linear program using continuous job start times (bounded above by the sum of all task durations), a continuous makespan variable, and binary pairwise stage-ordering variables with tight big-M constraints.

Available input files (paths relative to working directory):
- data/jobs.csv — ordered list of jobs. Columns: job.
- data/stages.csv — ordered sequence of processing stages. Columns: stage.
- data/durations.csv — positive processing durations. Columns: job, stage, duration (unlisted job–stage pairs have zero duration).
