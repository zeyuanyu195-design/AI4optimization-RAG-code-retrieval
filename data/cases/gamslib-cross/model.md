Sets
- I: items to ferry across the river (data/items.csv: item)
- T = (t_1, …, t_{|T|}): ordered time periods, with 1-based ordinal ord(t) ∈ {1, …, |T|} and transition periods T' = T \ {t_{|T|}} (data/periods.csv: period)
- P ⊆ I × I: incompatible item pairs (u, v) that cannot be left unattended together (data/incompatible_pairs.csv: item1, item2)

Parameters
- C: maximum number of items carried in the boat per crossing (parameters.csv: boat_item_capacity)
- dir_t = (−1)^{ord(t)−1}: crossing direction at period t (+1 near-to-far for odd ord(t), −1 far-to-near for even ord(t)), ∀ t ∈ T

Variables
- y_{i,t} ∈ {0, 1}, binary: 1 if item i is on the far bank at time t, ∀ i ∈ I, t ∈ T
- cross_{i,t} ≥ 0, continuous: amount of item i transported during the transition starting at period t, ∀ i ∈ I, t ∈ T'
- done_t ≥ 0, continuous: completion indicator at period t (1 when all items are on the far bank), ∀ t ∈ T

Objective
- max Σ_{t∈T} done_t

Constraints
- Initial bank state: y_{i,t_1} = 0, ∀ i ∈ I
- State transition across river: y_{i,t_{k+1}} − y_{i,t_k} − dir_{t_k} · cross_{i,t_k} = 0, ∀ i ∈ I, k ∈ {1, …, |T| − 1}
- Completion upper bound: done_t − y_{i,t} ≤ 0, ∀ i ∈ I, t ∈ T
- Boat capacity per transition: Σ_{i∈I} cross_{i,t_k} ≤ C, ∀ k ∈ {1, …, |T| − 1}
- Incompatible pair safety: dir_t · y_{u,t} + dir_t · y_{v,t} − done_t ≤ dir_t, ∀ (u, v) ∈ P, t ∈ T
