Sets
- R: regions (regions.csv: region)
- S: candidate tower sites (sites.csv: site)
- E ⊆ S × R: site i covers region j (coverage.csv: site, region); S_j = {i : (i,j) ∈ E}

Parameters
- p_j: population of region j (regions.csv: population)
- c_i: cost of building a tower at site i (sites.csv: build_cost)
- B: budget (parameters.csv: budget)

Variables
- build_i ∈ {0,1}: 1 if a tower is built at site i, ∀ i ∈ S
- covered_j ∈ {0,1}: 1 if region j is covered, ∀ j ∈ R

Objective
- max Σ_{j∈R} p_j · covered_j

Constraints
- Coverage: Σ_{i∈S_j} build_i ≥ covered_j, ∀ j ∈ R
- Budget: Σ_{i∈S} c_i · build_i ≤ B
