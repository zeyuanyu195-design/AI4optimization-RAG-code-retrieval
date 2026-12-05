A manufacturing facility processes `n_jobs` jobs through `n_machines` machines arranged in series as a permutation no-wait flow shop. Every job visits all machines in the fixed order `1, ..., n_machines`, is available at time zero, and requires a known processing time `processing_times[i][j]` on machine `i` for job `j`. Each machine processes at most one job at a time without preemption, and each job has a hard due date `due_dates[j]` by which its operation on the final machine must finish.

Under the no-wait requirement, consecutive operations of the same job must run back-to-back with zero intermediate waiting: for every job and every machine before the last, the start time on machine `i + 1` equals the start time on machine `i` plus the processing time on machine `i`. Jobs are ordered into a single Hamiltonian path via immediate-successor links (`n_jobs - 1` total links, at most one predecessor and one successor per job, no self-loops, and no antiparallel pairs). Whenever job `k` immediately follows job `j`, job `k`'s operation on every machine `i` cannot begin before job `j` finishes on machine `i`. Every job's completion time on the last machine cannot exceed its due date.

Determine the job sequence and operation start times that minimize the makespan (the latest completion time across all jobs on the final machine).

Available input files:
- data/instance.json: `n_jobs`, `n_machines`, `processing_times` (`n_machines x n_jobs` matrix where entry `[i][j]` is machine `i`'s processing time on job `j`), and `due_dates` (length-`n_jobs` array of job due dates).
