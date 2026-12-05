Sets
- `P`: candidate projects `i` (`data/items.csv`: `item_id`)
- `D`: exposure dimensions `k` (`data/dimensions.csv`: `dimension_id`)

Parameters
- `T_k`: target exposure benchmark for dimension `k` (`data/dimensions.csv`: `target_value`)
- `c_{i,k}`: contribution of project `i` to dimension `k` (`data/contributions.csv`: `contribution`, 0 if absent)

Variables
- `z_i in {0, 1}`: binary variable equal to 1 if project `i` is selected, for all `i in P`
- `d >= 0, continuous`: maximum absolute deviation across all dimensions
- `p_k >= 0, continuous`: shortfall below target `T_k` on dimension `k`, for all `k in D`
- `n_k >= 0, continuous`: surplus above target `T_k` on dimension `k`, for all `k in D`

Objective
- Minimize the maximum absolute deviation across all dimensions:
  `min d`

Constraints
- Dimension exposure balance: `sum_{i in P} c_{i,k} * z_i + p_k - n_k = T_k`, for all `k in D`
- Shortfall bound on maximum deviation: `d - p_k >= 0`, for all `k in D`
- Surplus bound on maximum deviation: `d - n_k >= 0`, for all `k in D`
