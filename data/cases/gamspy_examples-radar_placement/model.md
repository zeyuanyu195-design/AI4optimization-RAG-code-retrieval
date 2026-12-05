Sets
- J: candidate airport locations for weather radars (data/airports.csv: id)
- I: population centers / census tracts (data/population_centers.csv: id)
- L ⊆ J × I: valid airport–tract coverage links (data/coverage_links.csv: airport, pop_point)

Parameters
- P_i: population of census tract i (data/population_centers.csv: population)
- Q_{j,i}: terrain- and range-adjusted radar coverage quality score in [0, 1] for link (j, i) ∈ L (data/coverage_links.csv: quality)
- K: number of weather radars to build (data/parameters.csv: num_radars)

Variables
- x_j ∈ {0, 1}, binary: 1 if a weather radar is built at candidate airport j, ∀ j ∈ J
- z_{j,i} ∈ {0, 1}, binary: 1 if census tract i receives primary radar coverage from airport j, ∀ (j, i) ∈ L

Objective
- max Σ_{(j,i)∈L} P_i · Q_{j,i} · z_{j,i}

Constraints
- Radar budget: Σ_{j∈J} x_j = K
- Single primary radar per tract: Σ_{j∈J : (j,i)∈L} z_{j,i} ≤ 1, ∀ i ∈ I
- Facility opening linkage: z_{j,i} - x_j ≤ 0, ∀ (j, i) ∈ L
