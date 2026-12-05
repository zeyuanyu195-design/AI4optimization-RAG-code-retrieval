A logistics planner must route a single vehicle on a closed tour across a set of regional US cities so that every city is visited once and the vehicle returns to its starting city. Travel is symmetric along undirected inter-city links, and the distance of each unordered city pair is given for lower-triangular pairs in the city ordering.

Select the undirected inter-city links forming a single connected Hamiltonian tour—so every city has degree two and all disconnected subtours are eliminated—at minimum total tour distance.

Available input files (paths relative to working directory):
- data/cities.csv — ordered list of cities on the route. Columns: city, name.
- data/distances.csv — symmetric travel distances for lower-triangular unordered city pairs. Columns: city_i, city_j, distance.
