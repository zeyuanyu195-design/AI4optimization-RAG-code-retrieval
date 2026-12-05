Sets
- N: nodes (data/nodes.csv: node); s, t ∈ N: source and sink (nodes.csv: role)
- A ⊆ N × N: directed arcs (data/arcs.csv: start_node, end_node)

Parameters
- u_ij: capacity of arc (i,j) (arcs.csv: capacity)
- a_ij ∈ {0,1}: 1 if arc (i,j) is attackable (arcs.csv: attackable)
- K: attack budget (parameters.csv: attack_budget)
- φ: penalty per unit of flow on an attacked arc (parameters.csv: interdiction_penalty_per_unit_flow)

Variables
- ρ_n free: dual of flow balance at node n, ∀ n ∈ N
- π_ij ≥ 0: dual price of the capacity of arc (i,j), ∀ (i,j) ∈ A
- x_ij ∈ {0,1}: 1 if arc (i,j) is attacked, ∀ (i,j) ∈ A

Objective (post-attack maximum net flow, via LP duality of the inner max-flow problem)
- min Σ_{(i,j)∈A} u_ij · π_ij

Constraints
- Dual arc: ρ_j − ρ_i + π_ij + φ · a_ij · x_ij ≥ 0, ∀ (i,j) ∈ A
- Flow value: ρ_s − ρ_t = 1
- Budget: Σ_{(i,j)∈A} x_ij ≤ K

Inner (operator) problem being dualized, for fixed x: max v − φ Σ_{(i,j)∈A} a_ij x_ij y_ij s.t. Σ_{(k,n)∈A} y_kn − Σ_{(n,k)∈A} y_nk = −v if n = s, v if n = t, 0 otherwise, ∀ n ∈ N; 0 ≤ y_ij ≤ u_ij; v ≥ 0.
