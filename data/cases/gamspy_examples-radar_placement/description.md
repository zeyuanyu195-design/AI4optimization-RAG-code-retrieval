A meteorological agency designs a weather radar network by selecting candidate airport sites to monitor severe low-altitude weather across populated census tracts. Because radar resolution degrades with distance, Earth-curvature beam rise above ground level, and terrain line-of-sight obstructions, only physically viable airport-to-tract pairs are eligible for coverage, each characterized by a precomputed coverage quality score between zero and one.

Exactly num_radars airport sites must be equipped with weather radars. To prevent artificially stacking weak overlapping signals, each census tract may be assigned to at most one primary radar site, and a tract can only be assigned to an airport site via a valid coverage link if a radar is built at that airport. Choose which candidate airports receive radars and how census tracts are assigned to built radars so as to maximize total quality-weighted population coverage across all census tracts.

Available input files:
- data/airports.csv — candidate airport radar sites with coordinates and ground elevation. Columns: id, x, y, elevation.
- data/population_centers.csv — census tract centroids with population counts and ground elevation. Columns: id, x, y, population, elevation.
- data/coverage_links.csv — physically viable airport–tract coverage pairs with terrain-adjusted coverage quality scores and Euclidean distances. Columns: airport, pop_point, quality, distance.
- data/parameters.csv — scalar parameters. Columns: parameter, value (contains num_radars).
