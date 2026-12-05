A planner wants to split a set of large cities into a given number of groups (for example sales regions) so that cities in the same group are geographically close, while each group's total population stays near an equal share of the overall population.

Each city must be assigned to exactly one group. The target population of a group is the total population of all cities divided by the number of groups, and every group's total population may deviate from this target by at most a given amount (in millions) in either direction. To remove equivalent relabelings of the groups, the first city in the city list is placed in the first group.

The compactness of a grouping is measured by the sum, over all unordered pairs of cities placed in the same group, of the great-circle distance between the two cities. Decide the group of each city so as to minimize this total within-group pairwise distance.

Available input files (paths relative to working directory):
- data/cities.csv — one row per city. Columns: city, population_millions, lat, lon (degrees; informational).
- data/distances.csv — one row per unordered pair of distinct cities. Columns: city_i, city_j, distance_km (great-circle distance rounded to the nearest kilometre).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains num_groups and max_population_deviation_millions.
