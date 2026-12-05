A freight carrier wants to know the shortest road distance from every city in its network to every other city. The network consists of cities connected by two-way roads; each road has a length, and it can be travelled in either direction at the same length.

Model the problem as a single linear program that simultaneously routes, for every ordered pair of distinct cities (origin, destination), one unit of flow from the origin to the destination along the roads. Flows on roads may be fractional and are non-negative; the flow belonging to each origin is tracked separately for every directed road. For every origin and every other city, the flow of that origin arriving at the city must be at least the flow of that origin leaving the city plus one (the one unit delivered to that city). Flow of an origin may leave the origin city itself freely.

The total cost is the sum, over all origins and all directed roads, of the road length times the flow of that origin on that road. Find flows that minimize the total cost; the minimum equals the sum of all pairwise shortest-path distances.

Available input files (paths relative to working directory):
- data/cities.csv — one row per city. Columns: city.
- data/roads.csv — one row per two-way road (listed once). Columns: city_a, city_b, distance.
