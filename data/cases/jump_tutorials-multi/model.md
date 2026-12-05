Sets
- O: origin mills, locations with type = "origin" (data/locations.csv: location, type)
- D: destination markets, locations with type = "destination" (data/locations.csv: location, type)
- P: products (data/products.csv: product)

Parameters
- s_{i,k}: maximum supply of product k at origin i (data/supply.csv: supply)
- d_{j,k}: exact demand for product k at destination j (data/demand.csv: demand)
- c_{i,j,k}: shipping cost per unit of product k from origin i to destination j (data/cost.csv: cost)
- u: maximum combined shipment across all products on any origin–destination route (data/parameters.csv: max_route_flow)

Variables
- x_{i,j,k} ≥ 0, continuous: units of product k shipped from origin i to destination j, ∀ i ∈ O, j ∈ D, k ∈ P

Objective
- min Σ_{i∈O} Σ_{j∈D} Σ_{k∈P} c_{i,j,k} · x_{i,j,k}

Constraints
- Supply limit: Σ_{j∈D} x_{i,j,k} ≤ s_{i,k}, ∀ i ∈ O, k ∈ P
- Demand satisfaction: Σ_{i∈O} x_{i,j,k} = d_{j,k}, ∀ j ∈ D, k ∈ P
- Route bundle capacity: Σ_{k∈P} x_{i,j,k} ≤ u, ∀ i ∈ O, j ∈ D
