Sets
- I: ports (ports.csv: port)
- J: candidate voyages (voyages.csv: voyage)
- K: ship classes (ship_classes.csv: ship_class)
- P_j ⊆ I: ports visited by voyage j (voyage_ports.csv)
- SC ⊆ I×K: class k can call at port i (port_ship_capability.csv)
- VC = {(j,k) : (i,k) ∈ SC ∀ i ∈ P_j}: feasible voyage/class combinations (derived)

Parameters
- d_i: men waiting at port i (ports.csv: men_to_transport)
- q_k: capacity of a class-k ship in men (ship_classes.csv: capacity_men)
- n_k: number of class-k ships (ship_classes.csv: ships_available)
- L_j: distance of voyage j (voyages.csv: distance)
- w1, w2, w3: objective weights (parameters.csv: weight_ship_voyages, weight_ship_distance, weight_personnel_distance)

Variables
- z_jk ∈ {0,…,n_k} integer: number of times voyage j is sailed by a class-k ship, ∀ (j,k) ∈ VC
- y_jki ≥ 0, continuous: men picked up at port i on voyage j by class k, ∀ (j,k) ∈ VC, i ∈ P_j

Objective
- min w1·Σ_{(j,k)∈VC} z_jk + w2·Σ_{(j,k)∈VC} L_j·z_jk + w3·Σ_{(j,k)∈VC} Σ_{i∈P_j} L_j·y_jki

Constraints
- Demand: Σ_{(j,k)∈VC : i∈P_j} y_jki ≥ d_i, ∀ i ∈ I
- Voyage capacity: Σ_{i∈P_j} y_jki ≤ q_k·z_jk, ∀ (j,k) ∈ VC
- Fleet limit: Σ_{j:(j,k)∈VC} z_jk ≤ n_k, ∀ k ∈ K
