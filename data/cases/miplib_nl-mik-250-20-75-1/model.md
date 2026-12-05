Sets
- I: compute stations (data/stations.csv: id)
- J: network-wide service products (data/products.csv: id)
- L: global capacity upgrade systems (data/global_systems.csv: id)

Parameters
- v_i, d_i, b_i: module profit, module capacity load, and base capacity of station i (data/stations.csv: lab_value, lab_load, base_capacity)
- p_j, u_j: profit per batch and maximum batch count of product j (data/products.csv: unit_value, max_batches)
- a_{i,j}: capacity consumed on station i per batch of product j, 0 if absent (data/production_consumption.csv: load)
- c_l, m_l: unit cost and maximum investment level of global system l (data/global_systems.csv: cost, max_level)
- K_gen, c_gen, G_max: capacity per generator, cost per generator, and maximum generators per station (data/parameters.csv: generator_capacity, generator_cost, max_generators)

Variables
- x_i in {0, 1}, binary: 1 if the local module is activated on station i, for all i in I
- y_j in [0, u_j], integer: number of accepted batches of product j, for all j in J
- z_l in [0, m_l], continuous: investment level in global system l, for all l in L
- g_i in [0, G_max], integer: number of local generators leased on station i, for all i in I

Objective
- max sum_{i in I} v_i * x_i + sum_{j in J} p_j * y_j - sum_{l in L} c_l * z_l - sum_{i in I} c_gen * g_i

Constraints
- Station capacity: d_i * x_i + sum_{j in J} a_{i,j} * y_j - sum_{l in L} z_l - K_gen * g_i <= b_i, for all i in I
