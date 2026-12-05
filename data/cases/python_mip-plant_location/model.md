Sets
- F: candidate plant sites (data/plants.csv: plant)
- C: clients (data/clients.csv: client)
- R: geographical regions (data/regions.csv: region), with regional plant subset F_r = {f ∈ F : x^{min}_r ≤ x^P_f ≤ x^{max}_r}
- K = {0, 1, …, D − 1}: ordered piecewise-linear breakpoint indices (data/pwl_breakpoints.csv: point), with segment indices S = {0, 1, …, D − 2}

Parameters
- (x^P_f, y^P_f), c_f: planar coordinates and maximum capacity of plant f ∈ F (data/plants.csv: x_coord, y_coord, max_capacity)
- (x^C_j, y^C_j), d_j: planar coordinates and demand of client j ∈ C (data/clients.csv: x_coord, y_coord, demand)
- x^{min}_r, x^{max}_r: horizontal coordinate bounds of region r ∈ R (data/regions.csv: x_min, x_max)
- dist_{f,j} = round(√((x^P_f − x^C_j)² + (y^P_f − y^C_j)²), 1): rounded Euclidean shipping cost per unit from f ∈ F to j ∈ C
- v_{f,k}, vn_{f,k}: capacity value and installation cost at breakpoint k ∈ K for plant f ∈ F (data/pwl_breakpoints.csv: capacity_point, installation_cost)

Variables
- 0 ≤ z_f ≤ c_f, continuous: installed production capacity of plant f ∈ F
- u_f ∈ {0, 1}, binary: 1 if plant f ∈ F may have positive installed capacity
- x_{f,j} ≥ 0, continuous: quantity shipped from plant f ∈ F to client j ∈ C
- y_f ≥ 0, continuous: piecewise-linear installation cost of plant f ∈ F
- w_{f,k} ≥ 0, continuous: interpolation weight at breakpoint k ∈ K for plant f ∈ F
- b_{f,s} ∈ {0, 1}, binary: 1 if segment [k = s, k = s + 1] is active for plant f ∈ F, ∀ s ∈ S

Objective
- min Σ_{f∈F} Σ_{j∈C} dist_{f,j} · x_{f,j} + Σ_{f∈F} y_f

Constraints
- Plant activation bound: z_f − c_f · u_f ≤ 0, ∀ f ∈ F
- Single active plant per region: Σ_{f∈F_r} u_f ≤ 1, ∀ r ∈ R
- Client demand satisfaction: Σ_{f∈F} x_{f,j} = d_j, ∀ j ∈ C
- Plant shipment capacity: Σ_{j∈C} x_{f,j} − z_f ≤ 0, ∀ f ∈ F
- Breakpoint convexity: Σ_{k∈K} w_{f,k} = 1, ∀ f ∈ F
- Capacity interpolation: z_f − Σ_{k∈K} v_{f,k} · w_{f,k} = 0, ∀ f ∈ F
- Cost interpolation: y_f − Σ_{k∈K} vn_{f,k} · w_{f,k} = 0, ∀ f ∈ F
- Active segment selection: Σ_{s∈S} b_{f,s} = 1, ∀ f ∈ F
- Adjacent-breakpoint weight bounds: w_{f,0} − b_{f,0} ≤ 0; w_{f,k} − b_{f,k−1} − b_{f,k} ≤ 0 (∀ k ∈ {1, …, D − 2}); w_{f,D−1} − b_{f,D−2} ≤ 0, ∀ f ∈ F
