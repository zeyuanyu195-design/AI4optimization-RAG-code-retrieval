A coordinator assigns a set of tasks to a pool of workers to minimize total assignment cost. Every task must be assigned to exactly one worker, and each worker can perform at most one task.

In addition to individual capacity and task coverage, worker compatibility rules govern which subsets of workers may be active simultaneously. The workforce is organized into disjoint worker groups, and each group specifies a collection of allowed two-worker pairs. A worker is considered active if assigned to a task, and a pair indicator equals one if and only if both workers in that allowed pair are active (enforced via linear conjunction bounds on the sum of the two workers' activity indicators minus twice the pair indicator). Within every group, the pair indicators across its allowed pairs must sum to one, ensuring that an allowed compatible pair is jointly active in each group.

Available input files:
- data/workers.csv — one row per worker. Columns: worker.
- data/tasks.csv — one row per task. Columns: task.
- data/costs.csv — assignment cost for each worker–task pair. Columns: worker, task, cost.
- data/allowed_pairs.csv — allowed two-worker subgroups within each worker group. Columns: group, pair_index, worker_a, worker_b.
