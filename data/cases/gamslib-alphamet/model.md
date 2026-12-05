Sets
- I: ordered letters, with 1-based ordinal ord(j) ∈ {1, …, |I|} indexing candidate digit slots j ∈ I (data/letters.csv: letter)
- L ⊆ I: subset of leading letters where is_leading = 1 (data/letters.csv: is_leading)
- K = (k_1, …, k_{|K|}): ordered positional slices from least to most significant, with carries defined on K' = K \ {k_{|K|}} (data/slices.csv: slice)

Parameters
- lhs_{k,i}: occurrence count of letter i on the left-hand side of slice k, 0 if absent (lhs_counts.csv: count), ∀ k ∈ K, i ∈ I
- rhs_{i,k}: occurrence count of letter i on the right-hand side of slice k, 0 if absent (rhs_counts.csv: count), ∀ i ∈ I, k ∈ K
- B: numeral radix (parameters.csv: radix)
- v_min: minimum allowed digit value for leading letters (parameters.csv: min_leading_value)
- d_j = ord(j) − 1: digit value associated with slot j ∈ I

Variables
- x_{i,j} ∈ {0, 1}, binary: 1 if letter i is assigned digit value d_j, ∀ i ∈ I, j ∈ I
- y_i ∈ ℝ, continuous: assigned digit value of letter i, ∀ i ∈ I
- c_k ∈ ℤ_{\ge 0}, integer: carry from slice k to the next slice, ∀ k ∈ K'

Objective
- min Σ_{k∈K'} c_k

Constraints
- Slice addition balance: c_{k_{q-1}} · 𝟙[q > 1] + Σ_{i∈I} (lhs_{k_q,i} − rhs_{i,k_q}) · y_i − B · c_{k_q} · 𝟙[q < |K|] = 0, ∀ q ∈ {1, …, |K|}
- Assigned digit value: y_i − Σ_{j∈I} (ord(j) − 1) · x_{i,j} = 0, ∀ i ∈ I
- One digit per letter: Σ_{j∈I} x_{i,j} = 1, ∀ i ∈ I
- One letter per digit: Σ_{i∈I} x_{i,j} = 1, ∀ j ∈ I
- Leading letter bound: y_i ≥ v_min, ∀ i ∈ L
