Sets
- S: candidate emergency centre sites (data/sites.csv: site)
- R: service regions requiring emergency coverage (data/regions.csv: region)
- C ⊆ R × S: admissible coverage pairs (r, s) where a centre at site s can serve region r (data/coverage.csv: region, site)

Parameters
- b_r: minimum number of covering emergency centres required for region r (data/regions.csv: min_centres)

Variables
- x_s ∈ {0, 1}, binary: 1 if an emergency centre is established at candidate site s, ∀ s ∈ S

Objective
- min Σ_{s∈S} x_s

Constraints
- Regional emergency coverage: Σ_{s∈S : (r,s)∈C} x_s ≥ b_r, ∀ r ∈ R
