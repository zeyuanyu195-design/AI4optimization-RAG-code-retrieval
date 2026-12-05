A manager assigns a set of tasks of varying sizes to a pool of workers at minimum total assignment cost. Every task must be assigned to exactly one worker. Unlike one-to-one assignment, a worker may be assigned multiple tasks provided that the sum of the sizes of all tasks assigned to that worker does not exceed a uniform per-worker maximum workload capacity.

Determine a binary worker-to-task assignment that covers every task without exceeding any worker's workload capacity and minimizes the total cost of the assignments.

Available input files:
- data/workers.csv — one row per worker. Columns: worker.
- data/tasks.csv — one row per task with its workload size. Columns: task, size.
- data/costs.csv — assignment cost for each worker–task pair. Columns: worker, task, cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value (contains total_size_max).
