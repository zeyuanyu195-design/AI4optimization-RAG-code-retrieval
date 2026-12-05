Sets
- I: organizational depots (data/depots.csv: depot)
- IS ⊆ I: singleton set containing the selected target depot, IS = {i ∈ I : is_target_i = 1} (data/depots.csv: is_target)
- JI: input metrics, where category = 'input' (data/metrics.csv: metric, category)
- JO: output metrics, where category = 'output' (data/metrics.csv: metric, category)

Parameters
- d_{i,j}: observed level of metric j at depot i (depot_data.csv: value)
- vlo: minimum permissible input weight (parameters.csv: input_weight_lb)
- ulo: minimum permissible output weight (parameters.csv: output_weight_lb)
- norm: normalizing constant for the target depot's weighted input (parameters.csv: normalizing_constant)

Variables
- v_j ≥ vlo, continuous: multiplier weight assigned to input metric j, ∀ j ∈ JI
- u_j ≥ ulo, continuous: multiplier weight assigned to output metric j, ∀ j ∈ JO

Objective
- max Σ_{s∈IS} Σ_{j∈JO} d_{s,j} · u_j

Constraints
- Target input normalization: Σ_{j∈JI} d_{s,j} · v_j = norm, ∀ s ∈ IS
- Peer efficiency bound (constant returns to scale): Σ_{j∈JO} d_{i,j} · u_j − Σ_{j∈JI} d_{i,j} · v_j ≤ 0, ∀ i ∈ I
