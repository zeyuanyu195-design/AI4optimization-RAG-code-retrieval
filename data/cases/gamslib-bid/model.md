Sets
- V: vendors (data/vendors.csv: vendor)
- S: ordered volume segments (data/segments.csv: segment), with successor s+1 in S
- VS = {(v, s) ∈ V × S : q^{max}_{v,s} > 0}: offered vendor–segment bid brackets (data/bids.csv: vendor, segment)

Parameters
- R: total required purchase quantity (data/parameters.csv: requirement)
- f^0_{v,s}: initial setup cost recorded on bracket (v, s) (data/bids.csv: setup)
- p_{v,s}: marginal unit price on bracket (v, s) (data/bids.csv: price)
- q^{min}_{v,s}, q^{max}_{v,s}: minimum and maximum purchase quantities on bracket (v, s) (data/bids.csv: q_min, q_max)
- f_{v,s}: effective segment intercept rippled sequentially along S: initialized at f_{v,s} = f^0_{v,s}, and for each s ∈ S with (v, s) ∈ VS and (v, s+1) ∈ VS, updated via f_{v,s+1} = f_{v,s} + q^{max}_{v,s} · (p_{v,s} − p_{v,s+1})

Variables
- x_{v,s} ≥ 0, continuous: purchase quantity on bracket (v, s), ∀ (v, s) ∈ VS
- y_{v,s} ∈ {0, 1}: 1 if bracket (v, s) is selected, ∀ (v, s) ∈ VS

Objective
- min Σ_{(v,s) ∈ VS} (p_{v,s} · x_{v,s} + f_{v,s} · y_{v,s})

Constraints
- Total requirement: Σ_{(v,s) ∈ VS} x_{v,s} = R
- Segment lower bound: x_{v,s} ≥ q^{min}_{v,s} · y_{v,s}, ∀ (v, s) ∈ VS
- Segment upper bound: x_{v,s} ≤ q^{max}_{v,s} · y_{v,s}, ∀ (v, s) ∈ VS
- At most one segment per vendor: Σ_{s : (v,s) ∈ VS} y_{v,s} ≤ 1, ∀ v ∈ V
