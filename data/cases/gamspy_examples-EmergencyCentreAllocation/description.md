A regional planner selects candidate sites at which to build emergency response centres so that every service region is within response reach of at least its required minimum number of open emergency centres. Installing an emergency centre at a candidate site is a binary decision (either a centre is built at that site or not), and each open centre costs one unit toward the total facility count.

A binary service-coverage relation specifies which candidate sites are able to respond to emergencies in each service region. For every region, the total number of open emergency centres across all candidate sites capable of serving that region must be at least the region's minimum required centre coverage.

Determine the subset of candidate sites at which to establish emergency centres so as to minimize the total number of emergency centres constructed while satisfying every region's coverage requirement.

Available input files (paths relative to working directory):
- data/sites.csv — candidate emergency centre locations. Columns: site.
- data/regions.csv — service regions and their minimum required covering centres. Columns: region, min_centres.
- data/coverage.csv — pairs of service regions and candidate sites within response range. Columns: region, site.
