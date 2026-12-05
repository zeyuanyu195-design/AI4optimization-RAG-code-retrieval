Sets
- J: continuous decision components (data/variables.csv: variable)
- K: linear restrictions (data/constraints.csv: constraint), partitioned into upper-bound subset K_≤ = {k ∈ K : sense_k = "<="} and equality subset K_= = {k ∈ K : sense_k = "="}

Parameters
- l_j, u_j: lower and upper bounds on component j (data/variables.csv: lower_bound, upper_bound)
- c_j: objective coefficient of component j (data/variables.csv: obj_coeff)
- b_k: right-hand-side value of restriction k (data/constraints.csv: rhs)
- a_{k,j}: coefficient of component j in restriction k (data/coefficients.csv: coefficient; 0 if unlisted)

Variables
- l_j ≤ x_j ≤ u_j, continuous: operating level of decision component j, ∀ j ∈ J

Objective
- min Σ_{j∈J} c_j · x_j

Constraints
- Upper-bound restrictions: Σ_{j∈J} a_{k,j} · x_j ≤ b_k, ∀ k ∈ K_≤
- Equality restrictions: Σ_{j∈J} a_{k,j} · x_j = b_k, ∀ k ∈ K_=
