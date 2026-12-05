A service business plans daily shift staffing over a multi-day horizon using a pool of equally skilled employed workers supplemented by temporary agency workers. There is one shift per workday, and each shift `s` requires `requirement` total workers. Employed workers can only be assigned to shifts for which they are listed in the `availability` table (at most once per shift), while any remaining staffing shortfall on shift `s` is covered by hiring non-negative extra temporary workers `Slack[s]`.

The business follows a two-priority hierarchical policy with relative degradation tolerance `rel_tol`. The primary priority minimizes total hired temporary workers `totSlack = sum_s Slack[s]`. Because employed workers have no per-worker shift caps in the primary problem, each shift decouples and the minimum achievable total temporary staffing `Opt(totSlack)` equals the sum over all shifts `s` of `max(0, requirement[s] - |A_s|)`, where `|A_s|` is the number of employed workers available for shift `s`.

Allowing total temporary workers `totSlack` to exceed `Opt(totSlack)` by at most fraction `rel_tol` — that is, enforcing `totSlack <= (1 + rel_tol) * Opt(totSlack)` — the secondary fairness problem assigns available employed workers to shifts so as to balance workloads. Specifically, let `TotShifts[w]` be the total number of shifts worked by employed worker `w`, with `minShift <= TotShifts[w] <= maxShift` for every worker `w`. Minimize the workload spread `maxShift - minShift` across all employed workers while satisfying every shift's staffing requirement and the primary temporary-worker tolerance cap.

Available input files (paths relative to working directory):
- data/shifts.csv — daily shifts and staffing requirements. Columns: shift, requirement.
- data/workers.csv — employed workers and daily wage rates. Columns: worker, pay.
- data/availability.csv — feasible `(worker, shift)` pairs indicating when each employed worker is available. Columns: worker, shift.
- data/parameters.csv — scalar parameters (parameter, value): rel_tol.
