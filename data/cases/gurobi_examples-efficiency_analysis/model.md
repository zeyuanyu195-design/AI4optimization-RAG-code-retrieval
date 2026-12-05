Sets
- H: franchised garages (data/garages.csv: garage), with singleton target subset H* = {h ∈ H : is_target_h = 1}
- I: input metrics, where category = 'input' (data/metrics.csv: metric, category)
- R: output metrics, where category = 'output' (data/metrics.csv: metric, category)

Parameters
- x_hi: observed value of input metric i at garage h (garage_data.csv: value for i ∈ I)
- y_hr: observed value of output metric r at garage h (garage_data.csv: value for r ∈ R)
- γ: target weighted-input normalizing constant (parameters.csv: normalizing_constant)

Variables
- v_i ≥ 0, continuous: multiplier weight assigned to input metric i, ∀ i ∈ I
- u_r ≥ 0, continuous: multiplier weight assigned to output metric r, ∀ r ∈ R

Objective
- max Σ_{k∈H*} Σ_{r∈R} y_kr · u_r

Constraints
- Peer efficiency ratio bound: Σ_{r∈R} y_hr · u_r − Σ_{i∈I} x_hi · v_i ≤ 0, ∀ h ∈ H
- Target input normalization: Σ_{i∈I} x_ki · v_i = γ, ∀ k ∈ H*
