An industrial firm plans to install production plants across geographical regions, choose each plant's installed production capacity, and allocate client demands to plants so as to minimize the sum of plant installation costs and client shipping costs.

Each candidate plant site has planar coordinates and a site-specific maximum installable production capacity. Candidate plant sites are partitioned into geographical regions defined by horizontal coordinate intervals `[x_min, x_max]`, and in each region at most one candidate plant may be given a positive installed capacity.

Each client has planar coordinates and a known demand that must be satisfied in full by nonnegative shipments from the candidate plants. Total shipments dispatched from any plant cannot exceed its installed production capacity. The unit shipping cost between any candidate plant and client equals the Euclidean distance between their planar coordinates rounded to one decimal place.

For each candidate plant, the concave nonlinear relationship between installed capacity and installation cost is represented by piecewise-linear interpolation over an ordered grid of uniformly spaced capacity breakpoints from zero up to the plant's maximum capacity. A convex combination of breakpoint weights determines both the plant's installed capacity and its installation cost, subject to an adjacency restriction requiring all positive weights to lie on a single active segment between two consecutive breakpoints.

Determine which plant (if any) to activate in each region, the installed capacity and piecewise-linear installation cost of every plant, and the plant-to-client shipments that minimize total shipping plus installation cost.

Available input files:
- data/plants.csv — candidate plant locations and maximum capacities. Columns: plant, x_coord, y_coord, max_capacity.
- data/clients.csv — client locations and demands. Columns: client, x_coord, y_coord, demand.
- data/regions.csv — regional x-coordinate bounds limiting each region to at most one active plant. Columns: region, x_min, x_max.
- data/pwl_breakpoints.csv — ordered piecewise-linear capacity and installation-cost breakpoints per plant. Columns: plant, point, capacity_point, installation_cost.
