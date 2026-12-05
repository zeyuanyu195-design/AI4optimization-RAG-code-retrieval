A staffing manager must assign candidate personnel resources to open job positions under a limited hiring budget. Each candidate resource has an evaluated matching score and an assignment cost for each compatible job position.

Every resource may be assigned to at most one job position. Each job position should be filled by assigning one resource, or else left unfilled via a non-negative gap variable so that the problem remains feasible when the total budget cannot cover filling every position. Total assignment costs across all selected resource-job pairs must not exceed the available budget.

Determine the binary resource-to-job assignments and any unfilled-job gap quantities to maximize the total matching score of selected assignments minus a per-position penalty (`unfilled_job_penalty`) times the sum of unfilled job gaps.

Available input files (paths relative to working directory):
- data/resources.csv — candidate personnel resources. Columns: resource.
- data/jobs.csv — open job positions. Columns: job.
- data/combinations.csv — compatible resource-job pairs with matching scores and assignment costs. Columns: resource, job, matching_score, cost.
- data/parameters.csv — scalar parameters (parameter, value): budget, unfilled_job_penalty.
