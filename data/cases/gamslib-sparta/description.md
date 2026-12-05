A military manpower planner schedules annual recruitments over a multi-year planning horizon to maintain required active-duty troop levels at minimum total inflation-adjusted enlistment cost.

At the start of each planning year, recruits may be enlisted under several contract length options, where each option keeps its recruits on active duty for its specified duration in consecutive years (starting in the enlistment year and departing at the start of the year once that duration has elapsed). No prior troops are carried into the first planning year. Enlisting one unit of recruits in a given year under a given contract option incurs a cost equal to that year's inflation index multiplied by the contract option's base cost of service. Recruitment quantities may be fractional.

In every year of the horizon, total active-duty enlisted personnel (prior-year active force, if any, plus new recruits entering that year minus recruits whose contracts expire at the start of that year) must be at least that year's troop requirement. Determine the recruitment schedule and annual active-duty force levels that minimize total cost over the horizon.

Available input files (paths relative to working directory):
- data/periods.csv — ordered planning years. Columns: year, inflation_index, troop_requirement.
- data/enlistments.csv — enlistment contract options. Columns: enlistment, duration_years, base_cost.
