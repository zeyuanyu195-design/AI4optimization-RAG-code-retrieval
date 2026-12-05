Sets
- N: network nodes (data/nodes.csv: node)
- K: commodities appearing in data/node_commodities.csv (commodity)
- NC ⊆ N × K: node–commodity pairs with nonzero imbalance (data/node_commodities.csv: node, commodity), partitioned into NC_S = {(n,k) ∈ NC : b_nk < 0} and NC_D = {(n,k) ∈ NC : b_nk > 0}
- A ⊆ N × N: directed arcs (data/arcs.csv: start_node, end_node), with jointly capacitated subset A_J = {(i,j) ∈ A : u_ij ≥ 0}
- AC ⊆ A × K: allowed arc–commodity triples (data/arc_commodities.csv: start_node, end_node, commodity), with individually capacitated subset AC_S = {(i,j,k) ∈ AC : u_ijk ≥ 0}

Parameters
- b_nk: signed imbalance of commodity k at node n (data/node_commodities.csv: supply_demand)
- u_ij: joint flow capacity on arc (i,j) when u_ij ≥ 0 (data/arcs.csv: capacity)
- a_ij ∈ {0,1}: 1 if arc (i,j) is attackable (data/arcs.csv: attackable)
- c_ijk: unit shipping cost of commodity k on arc (i,j) (data/arc_commodities.csv: cost)
- u_ijk: individual capacity of commodity k on arc (i,j) when u_ijk ≥ 0 (data/arc_commodities.csv: capacity)
- B: maximum number of attacked arcs (data/parameters.csv: attack_budget)
- M = |N| · max_{(i,j,k)∈AC} c_ijk: derived unit penalty on unsatisfied supply or demand; interdiction surcharge is 2M + 1

Variables
- ρ_nk ∈ ℝ, continuous (free): dual potential for flow balance of commodity k at node n, ∀ n ∈ N, k ∈ K
- π^J_ij ≤ 0, continuous: dual price of joint capacity on arc (i,j), ∀ (i,j) ∈ A_J
- π^S_ijk ≤ 0, continuous: dual price of individual capacity for (i,j,k), ∀ (i,j,k) ∈ AC_S
- x_ij ∈ {0,1}, binary: 1 if arc (i,j) is interdicted, ∀ (i,j) ∈ A

Objective
- max Σ_{(i,j)∈A_J} u_ij · π^J_ij + Σ_{(i,j,k)∈AC_S} u_ijk · π^S_ijk + Σ_{(n,k)∈NC} b_nk · ρ_nk

Constraints
- Dual arc–commodity feasibility: ρ_jk − ρ_ik + π^S_ijk · 𝕀[(i,j,k)∈AC_S] + π^J_ij · 𝕀[(i,j)∈A_J] − (2M + 1) · a_ij · x_ij ≤ c_ijk, ∀ (i,j,k) ∈ AC
- Unsatisfied supply dual bound: −ρ_nk ≤ M, ∀ (n,k) ∈ NC_S
- Unsatisfied demand dual bound: ρ_nk ≤ M, ∀ (n,k) ∈ NC_D
- Interdiction budget: Σ_{(i,j)∈A} x_ij ≤ B
