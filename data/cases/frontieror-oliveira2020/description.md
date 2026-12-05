A manufacturing facility schedules a set of jobs across a given number of identical parallel machines. Each job has an integer processing time, a positive integer priority weight, and an integer due date. Every machine is available starting at time zero and can process at most one job at a time; once started, a job runs without preemption or machine transfer until completion at its start time plus processing time. Idle time between jobs on a machine is allowed, and every job must be assigned to and processed on exactly one machine within the planning horizon.

Unless explicitly provided in the input, the planning horizon equals the floor of total processing time minus maximum single-job processing time divided by the number of machines, plus the maximum processing time. Each job finishes no later than this horizon, so its start time cannot exceed the horizon minus its processing time.

A job's tardiness is the amount by which its completion time exceeds its due date, or zero if completed on or before its due date. Determine machine assignments, pairwise job sequencing on shared machines, and job start times to minimize the total weighted tardiness across all jobs.

Available input files:
- `data/instance.json`: JSON object containing `parameters.m` (number of identical parallel machines), optional `time_horizon`, and `jobs` (list of objects with `id`, `processing_time`, `weight`, and `due_date`).
