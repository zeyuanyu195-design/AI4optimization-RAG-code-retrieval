Sets
- T: commuter households (data/responses.csv: household), with sample size N = |T|
- P: explanatory covariates (data/covariates.csv: covariate), partitioned into P_fix = {p ∈ P : is_normalized_unit = 1} and P_free = P ∖ P_fix

Parameters
- y_t ∈ {0, 1}: observed binary mode choice of household t (data/responses.csv: choice)
- X_{tp}: raw value of covariate p for household t (data/features.csv: value)
- δ: half-width bound on free covariate coefficients (data/parameters.csv: delta)
- β_0: fixed scale value for unit-normalized covariates (data/parameters.csv: unit_beta)
- μ_p = (1 / N) Σ_{t∈T} X_{tp}: sample mean of covariate p, ∀ p ∈ P
- σ_p = sqrt( (1 / (N − 1)) Σ_{t∈T} (X_{tp} − μ_p)^2 ): sample standard deviation of covariate p, ∀ p ∈ P
- X̃_{tp} = (X_{tp} − μ_p) / σ_p if σ_p > 0 else 1: standardized covariate matrix, ∀ t ∈ T, p ∈ P
- ω_t = β_0 · Σ_{p∈P_fix} |X̃_{tp}| + δ · Σ_{p∈P_free} |X̃_{tp}|: tight big-M bound for household t, ∀ t ∈ T

Variables
- z_t ∈ {0, 1}, binary: 1 if sign coincidence holds for household t, ∀ t ∈ T
- β_p, continuous: covariate score coefficient, fixed at β_p = β_0 for p ∈ P_fix and bounded by −δ ≤ β_p ≤ δ for p ∈ P_free

Objective
- max Σ_{t∈T} z_t

Constraints
- Sign coincidence: (1 − 2 y_t) Σ_{p∈P} X̃_{tp} · β_p + ω_t · z_t ≤ ω_t, ∀ t ∈ T
