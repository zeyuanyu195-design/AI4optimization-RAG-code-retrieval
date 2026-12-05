Sets
- N: stocked items (data/items.csv: item)
- M: allowed ordering-frequency options (data/order_frequencies.csv: option)

Parameters
- Dv_n: demand rate times unit cost of item n (items.csv: demand_value_rate)
- Y_m: number of orders per cycle under option m (order_frequencies.csv: orders)
- N̄: maximum number of replenishments (parameters.csv: max_replenishments)
- κ: replenishment multiplier (parameters.csv: replenishment_multiplier)
- φ: cycle-stock factor (parameters.csv: cycle_stock_factor)
- C_nm = φ · Dv_n / Y_m: average cycle-stock value of item n under option m

Variables
- z_nm ∈ {0,1}: 1 if item n is ordered with option m, ∀ n ∈ N, m ∈ M
- x_n ∈ [min_m Y_m, max_m Y_m], continuous: number of orders of item n, ∀ n ∈ N

Objective
- min Σ_{n∈N} Σ_{m∈M} C_nm · z_nm

Constraints
- Replenishment capacity: Σ_{n∈N} x_n ≤ κ · N̄
- Order count definition: Σ_{m∈M} Y_m · z_nm = x_n, ∀ n ∈ N
- One option per item: Σ_{m∈M} z_nm = 1, ∀ n ∈ N
