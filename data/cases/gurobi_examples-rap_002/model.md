Sets
- R: candidate personnel resources (data/resources.csv: resource)
- J: open job positions (data/jobs.csv: job)
- A ⊆ R × J: compatible resource-job pairs (data/combinations.csv: resource, job)

Parameters
- ms_{r,j}: matching score of assigning resource r to job j, ∀ (r, j) ∈ A (data/combinations.csv: matching_score)
- C_{r,j}: cost of assigning resource r to job j, ∀ (r, j) ∈ A (data/combinations.csv: cost)
- B: total available assignment budget (data/parameters.csv: budget)
- M: penalty per unfilled job position (data/parameters.csv: unfilled_job_penalty)

Variables
- x_{r,j} ∈ {0, 1}, binary: 1 if resource r is assigned to job j, ∀ (r, j) ∈ A
- g_j ≥ 0, continuous: unfilled-demand gap for job j, ∀ j ∈ J

Objective
- max Σ_{(r,j)∈A} ms_{r,j} · x_{r,j} − M · Σ_{j∈J} g_j

Constraints
- Job fulfillment with slack: Σ_{r:(r,j)∈A} x_{r,j} + g_j = 1, ∀ j ∈ J
- Resource single-assignment limit: Σ_{j:(r,j)∈A} x_{r,j} ≤ 1, ∀ r ∈ R
- Budget cap: Σ_{(r,j)∈A} C_{r,j} · x_{r,j} ≤ B
