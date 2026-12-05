A distributed Boolean network of `n` binary monitoring units (`i = 1, ..., n`) must be configured into a steady-state fixed point ("Resonance Lock") where every unit's next state equals its current state.

Each unit `i` operates in binary state `x_i in {0, 1}`, and an auxiliary reference index `0` is fixed to constant state `x_0 = 0` for any rule referencing input index `0`. In `network_rules.csv`, each unit `i` has three ordered input indices `(j_i, k_i, l_i)` in `{0, ..., n}` and an 8-entry binary truth table `(b_{i,0}, ..., b_{i,7})`. Each index `m in {0, ..., 7}` encodes the 3-bit input pattern `(x_{j_i}, x_{k_i}, x_{l_i})` with binary weights `4 * x_{j_i} + 2 * x_{k_i} + 1 * x_{l_i} = m`, and `b_{i,m} in {0, 1}` gives the resulting next state of unit `i` under pattern `m`.

For every unit `i`, exactly one binary configuration selector `z_{i,m}` (`m = 0, ..., 7`) is active, matching the input states `x_{j_i}`, `x_{k_i}`, and `x_{l_i}`, and steady-state stability requires `x_i` to equal the truth-table output `sum_{m=0..7} b_{i,m} * z_{i,m}`. Among all valid steady-state configurations, minimize the activation state `x_1` of unit 1.

Available input files:
- data/parameters.csv: parameter, value (`n`).
- data/network_rules.csv: i, j, k, l, b0, b1, b2, b3, b4, b5, b6, b7.
