A set of activities must be assigned to available facilities so that every activity is scheduled on exactly one facility. Multiple activities may share the same facility, including leaving a facility unused, and facilities have no capacity limit.

Whenever two distinct activities are assigned to the same facility, a pairwise interaction cost is incurred once for that unordered pair of activities (the input cost table lists symmetric entries for ordered pairs, so each unordered pair of co-located activities is counted once using its upper-triangular entry where the first activity precedes the second in the activity ordering). Pairs not listed in the interaction cost table have zero interaction cost.

Decide which facility each activity is assigned to in order to minimize the total pairwise interaction cost across all facilities.

Available input files (paths relative to working directory):
- data/activities.csv — ordered list of activities. Columns: activity.
- data/facilities.csv — available facilities. Columns: facility.
- data/interaction_costs.csv — symmetric pairwise interaction costs for scheduling two activities on the same facility. Columns: activity_1, activity_2, cost.
