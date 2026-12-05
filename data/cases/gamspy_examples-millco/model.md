Sets
- S: logging sites (data/sites.csv: site)
- M: wood mills (data/mills.csv: mill)

Parameters
- s_i: daily lumber supply at logging site i in truckloads (data/sites.csv: supply)
- d_j: daily lumber demand at mill j in truckloads (data/mills.csv: demand)
- dist_{i,j}: distance from logging site i to mill j in miles (data/distances.csv: distance)
- c: hauling cost multiplier per truckload-mile (data/parameters.csv: cost_per_haul)

Variables
- ship_{i,j} >= 0, continuous: daily truckloads of lumber hauled from logging site i to mill j, ∀ i ∈ S, j ∈ M

Objective
- min Σ_{i∈S} Σ_{j∈M} c · dist_{i,j} · ship_{i,j}

Constraints
- Site supply balance: Σ_{j∈M} ship_{i,j} = s_i, ∀ i ∈ S
- Mill demand balance: Σ_{i∈S} ship_{i,j} = d_j, ∀ j ∈ M
