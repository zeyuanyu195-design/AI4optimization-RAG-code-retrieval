A telecom company wants to build cell towers to provide signal coverage to the inhabitants of a city. The city has been split into regions, each with a known population. A number of candidate sites for towers have been identified; each site has a building cost, and a tower built there would provide signal to a known set of regions (its range is fixed). A region counts as covered if at least one tower that reaches it is built. The total building cost of the chosen towers may not exceed the available budget, which is expressed in the same monetary unit as the site costs.

Decide at which candidate sites to build towers so as to maximize the total population living in covered regions.

Available input files (paths relative to working directory):
- data/regions.csv — one row per region. Columns: region, population.
- data/sites.csv — one row per candidate tower site. Columns: site, build_cost.
- data/coverage.csv — one row per (site, region) pair such that a tower at the site covers the region. Columns: site, region.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains budget.
