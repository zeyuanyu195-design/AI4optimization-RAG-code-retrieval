Sets
- I: ordered activities (data/activities.csv: activity), with position pos(i) ∈ {0, …, |I|−1}
- J: available facilities (data/facilities.csv: facility)
- P = {(i, k) ∈ I × I : pos(i) < pos(k) and a_{i,k} > 0}: unordered conflicting activity pairs

Parameters
- a_{i,k}: interaction cost when activities i and k are scheduled on the same facility, 0 if absent (data/interaction_costs.csv: cost, evaluated on pos(i) < pos(k) to count each unordered pair once)

Variables
- xb_{i,j} ∈ {0, 1}, binary: 1 if activity i is scheduled on facility j, ∀ i ∈ I, j ∈ J
- y_{i,j,k} ≥ 0, continuous: co-location indicator for pair (i, k) on facility j, ∀ (i, k) ∈ P, j ∈ J

Objective
- min Σ_{(i,k)∈P} Σ_{j∈J} a_{i,k} · y_{i,j,k}

Constraints
- Activity assignment: Σ_{j∈J} xb_{i,j} = 1, ∀ i ∈ I
- Co-location linearization: y_{i,j,k} − xb_{i,j} − xb_{k,j} ≥ −1, ∀ (i, k) ∈ P, j ∈ J
