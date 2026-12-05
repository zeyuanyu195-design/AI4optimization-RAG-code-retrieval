A manufacturing facility operates `num_machines` identical parallel batch-processing machines, each with capacity `batch_capacity`. A set of `num_jobs` jobs must be scheduled, where each job has a release date (earliest time it can start processing), a processing time, and a capacity size.

Jobs are partitioned into sequential batches indexed `1, ..., num_jobs` on each machine. Every job must be assigned to exactly one batch on one machine, and the total size of jobs placed in any batch cannot exceed `batch_capacity`. All jobs in the same batch start simultaneously and finish together:
- A batch cannot start earlier than the release date of any job assigned to it.
- A batch's processing duration is at least the processing time of every job assigned to it.
- Consecutive batches on the same machine cannot overlap: batch `k` starts no earlier than batch `k - 1`'s start time plus batch `k - 1`'s processing duration.
- Each job's completion time equals the completion time (start time plus processing duration) of the batch to which it is assigned.

Determine the assignment of jobs to machine batches and batch start times to minimize total flow time, defined as the sum of job completion times across all jobs.

Available input files:
- data/instance.json: JSON object with `num_jobs`, `num_machines`, `batch_capacity`, and `jobs` (list of `{job_id, release_date, processing_time, size}`).
