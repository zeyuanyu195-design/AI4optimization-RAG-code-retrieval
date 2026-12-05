A coffee retailer plans to open a fixed number of new coffee shops across Chicago so that patrons of the city's public libraries are within minimal walking distance of a shop. Every public library location is treated both as a demand point that must be served and as a candidate location where a coffee shop may be opened.

Pairwise great-circle distances in miles are given between distinct public library locations (the distance from a location to itself is zero). Any candidate-to-library link whose distance meets or exceeds an upper validity threshold (`max_valid_distance_miles`) is considered invalid and forbidden. Every library must be linked to exactly one open coffee shop, a library can only be linked to a candidate location if a coffee shop is opened there, and the total number of opened coffee shops must equal `nb_shops`.

Select which candidate locations open as coffee shops and assign each library to one open coffee shop so as to minimize the total distance in miles across all library-to-shop assignments.

Available input files:
- `data/libraries.csv` — public library locations (both demand points and candidate shop sites). Columns: `library_id`, `latitude`, `longitude` (degrees; informational).
- `data/distances.csv` — pairwise great-circle distances between distinct library locations. Columns: `library_i`, `library_j`, `distance_miles`.
- `data/parameters.csv` — scalar parameters. Columns: `parameter`, `value` (`nb_shops`, `max_valid_distance_miles`).
