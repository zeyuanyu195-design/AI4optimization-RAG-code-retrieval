A coordinator assigns tasks to workers partitioned into teams so as to minimize total assignment cost. Each worker belongs to a designated team and can be assigned at most one task, while every task must be assigned to exactly one worker. In addition, to balance work across teams, the total number of tasks assigned to all members of any team cannot exceed a shared per-team task limit.

Find a binary worker-to-task assignment satisfying individual worker capacities, exact task coverage, and team-level task caps at minimum total assignment cost.

Available input files:
- data/workers.csv — one row per worker and their team membership. Columns: worker, team.
- data/tasks.csv — one row per task. Columns: task.
- data/costs.csv — assignment cost for each worker–task pair. Columns: worker, task, cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value (contains team_max).
