Sets
- P: products (data/products.csv: product)
- E: shippable (origin i, destination j, product p) triples (data/shipping.csv); L = {(i,j) : (i,j,p) ∈ E}: lanes
- S: (node, product) pairs with local supply (data/supply.csv: origin, product)
- B = {(n,p) : n is an origin or destination of some (·,·,p) ∈ E}: node–product balance pairs

Parameters
- κ_p: shipping cost per unit per km of product p (products.csv: cost_per_km)
- δ_ijp: lane distance (shipping.csv: distance_km); shipping cost c^x_ijp = κ_p · δ_ijp
- u^s_np, c^s_np: supply capacity and unit supply cost (supply.csv: capacity, cost)
- d_np: demand, 0 if not listed (demand.csv: demand)
- U: capacity of each lane for all products together (parameters.csv: arc_capacity)

Variables
- x_ijp ≥ 0, continuous: units of product p shipped on lane (i,j), ∀ (i,j,p) ∈ E
- 0 ≤ s_np ≤ u^s_np, continuous: units of product p sourced at node n, ∀ (n,p) ∈ S

Objective
- min Σ_{(i,j,p)∈E} κ_p · δ_ijp · x_ijp + Σ_{(n,p)∈S} c^s_np · s_np

Constraints
- Lane capacity: Σ_{p : (i,j,p)∈E} x_ijp ≤ U, ∀ (i,j) ∈ L
- Mass balance: [s_np if (n,p) ∈ S] + Σ_{(j,n,p)∈E} x_jnp − Σ_{(n,j,p)∈E} x_njp = d_np, ∀ (n,p) ∈ B
