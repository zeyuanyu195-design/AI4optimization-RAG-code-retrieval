Sets
- I: index set of complex equations and complex unknowns (data/rhs.csv: equation; alias j ∈ I for unknown columns in data/matrix.csv: variable)

Parameters
- A^{re}_{ij}: real part of complex coefficient (i, j) (data/matrix.csv: real_coeff)
- A^{im}_{ij}: imaginary part of complex coefficient (i, j) (data/matrix.csv: imag_coeff)
- b^{re}_i: real part of right-hand side for equation i (data/rhs.csv: real_rhs)
- b^{im}_i: imaginary part of right-hand side for equation i (data/rhs.csv: imag_rhs)

Variables
- rx_j ∈ (-∞, +∞), continuous: real part of complex unknown j, ∀ j ∈ I
- ix_j ∈ (-∞, +∞), continuous: imaginary part of complex unknown j, ∀ j ∈ I

Objective
- min 0 (pure feasibility linear system)

Constraints
- Real part balance: Σ_{j∈I} (A^{re}_{ij} · rx_j − A^{im}_{ij} · ix_j) = b^{re}_i, ∀ i ∈ I
- Imaginary part balance: Σ_{j∈I} (A^{im}_{ij} · rx_j + A^{re}_{ij} · ix_j) = b^{im}_i, ∀ i ∈ I
