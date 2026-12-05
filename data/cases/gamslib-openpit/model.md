Sets
- P: open pits (data/pits.csv: pit)
- S: ordered extraction segments s_1, …, s_{|S|} with 1-based ordinal ord(s) ∈ {1, …, |S|} (data/segments.csv: segment)
- T: ordered extraction periods t_1, …, t_{|T|} with 1-based ordinal ord(t) ∈ {1, …, |T|} (data/periods.csv: period)

Parameters
- nev_{p,s}: net extraction benefit per unit volume for pit p, segment s (data/segments.csv: net_benefit)
- evo_{p,s}: total extractable volume in pit p, segment s (data/segments.csv: volume)
- ρ, α_dem, α_pit: discount rate, total-resource demand share, and single-pit period demand cap share (data/parameters.csv: discount_rate, total_demand_share, max_pit_demand_share)
- D_t = (α_dem / |T|) · Σ_{p∈P} Σ_{s∈S} evo_{p,s}: product demand in period t ∈ T
- δ_t = (1 + ρ)^{1 − ord(t)}: discount factor in period t ∈ T

Variables
- b_{p,s,t} ∈ {0, 1}, binary: 1 if segment s in pit p can be extracted in period t, ∀ p ∈ P, s ∈ S, t ∈ T
- e_{p,s,t} ∈ {0, 1}, binary: 1 if segment s is the last extractable segment of pit p in period t (and start of t+1), ∀ p ∈ P, s ∈ S, t ∈ T
- open_{p,s} ∈ {0, 1}, binary: 1 if segment s in pit p is activated during the horizon, ∀ p ∈ P, s ∈ S
- ej_{p,t} ≥ 0, integer: ordinal index of the ending segment of pit p in period t, ∀ p ∈ P, t ∈ T
- out_{p,s,t} ≥ 0, continuous: volume extracted from pit p, segment s in period t, ∀ p ∈ P, s ∈ S, t ∈ T
- 0 ≤ pout_{p,t} ≤ α_pit · D_t, continuous: total output of pit p in period t, ∀ p ∈ P, t ∈ T

Objective
- max Σ_{p∈P} Σ_{s∈S} Σ_{t∈T} δ_t · nev_{p,s} · out_{p,s,t}

Constraints
- Unique ending segment: Σ_{s∈S} e_{p,s,t} = 1, ∀ p ∈ P, t ∈ T
- Ending ordinal definition: ej_{p,t} − Σ_{s∈S} ord(s) · e_{p,s,t} = 0, ∀ p ∈ P, t ∈ T
- Nondecreasing ending sequence: ej_{p,t_{k−1}} − ej_{p,t_k} ≤ 0, ∀ p ∈ P, k ∈ {2, …, |T|}
- Staircase eligibility: b_{p,s,t} = (b_{p,s−1,t} − e_{p,s−1,t} if ord(s) > 1 else 0) + (e_{p,s,t−1} if ord(t) > 1 else 0) + 1_{ord(t)=1 ∧ ord(s)=1}, ∀ p ∈ P, s ∈ S, t ∈ T
- Pit output accounting: pout_{p,t} − Σ_{s∈S} out_{p,s,t} = 0, ∀ p ∈ P, t ∈ T
- Period demand satisfaction: Σ_{p∈P} pout_{p,t} = D_t, ∀ t ∈ T
- Activation lower/upper coupling: open_{p,s} − b_{p,s,t} ≥ 0 ∀ p, s, t; open_{p,s} − Σ_{t∈T} b_{p,s,t} ≤ 0 ∀ p, s
- Period and total extraction limits: out_{p,s,t} − evo_{p,s} · b_{p,s,t} ≤ 0 ∀ p, s, t; Σ_{t∈T} out_{p,s,t} − evo_{p,s} · open_{p,s} ≤ 0 ∀ p, s
- Full extraction before successor activation: Σ_{t∈T} out_{p,s,t} − (evo_{p,s} · open_{p,s+1} if ord(s) < |S| else 0) ≥ 0, ∀ p ∈ P, s ∈ S
