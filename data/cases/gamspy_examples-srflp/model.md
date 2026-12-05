Sets
- I: ordered machines (data/machines.csv: machine), with 1-based ordinal ord(i) ∈ {1, …, |I|}
- IJ = {(i, j) ∈ I × I : ord(i) < ord(j)}: ordered upper-triangular machine pairs

Parameters
- len_i: corridor length of machine i (data/machines.csv: length)
- L = Σ_{k∈I} len_k: total corridor length across all machines
- flow_{i,j}: daily material transports from machine i to machine j, 0 if absent (data/flows.csv: flow)
- M_{i,j} = 2L − (len_i + len_j): tight big-M bound on 2|x_i − x_j|, ∀ (i, j) ∈ IJ

Variables
- x_i ∈ [len_i / 2, L − len_i / 2], continuous: center coordinate of machine i, ∀ i ∈ I
- delta_{i,j} ∈ ℝ, continuous: signed center difference x_i − x_j, ∀ (i, j) ∈ IJ
- dist_{i,j} ≥ 0, continuous: exact absolute center-to-center distance |x_i − x_j|, ∀ (i, j) ∈ IJ
- b_{i,j} ∈ {0, 1}, binary: 1 if x_i ≥ x_j (dist_{i,j} = delta_{i,j}), 0 if x_i ≤ x_j (dist_{i,j} = −delta_{i,j}), ∀ (i, j) ∈ IJ

Objective
- min Σ_{(i,j)∈IJ} (flow_{i,j} + flow_{j,i}) · dist_{i,j}

Constraints
- Center difference (defdelta): delta_{i,j} − x_i + x_j = 0, ∀ (i, j) ∈ IJ
- Absolute-value lower bounds: dist_{i,j} − delta_{i,j} ≥ 0 and dist_{i,j} + delta_{i,j} ≥ 0, ∀ (i, j) ∈ IJ
- Exact absolute-value upper bounds: dist_{i,j} − delta_{i,j} + M_{i,j} · b_{i,j} ≤ M_{i,j} and dist_{i,j} + delta_{i,j} − M_{i,j} · b_{i,j} ≤ 0, ∀ (i, j) ∈ IJ
- Non-overlapping machines (no_overlap): dist_{i,j} ≥ (len_i + len_j) / 2, ∀ (i, j) ∈ IJ
