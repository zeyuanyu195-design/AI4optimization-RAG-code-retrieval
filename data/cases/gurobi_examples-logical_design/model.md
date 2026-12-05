Sets
- G: candidate NOR gates (data/gates.csv: gate), with unique circuit output gate g_out where is_output_gate = 1
- E ⊆ G × G: maximal-network directed wiring arcs (c, p) from child gate c to parent gate p (data/gate_arcs.csv: child_gate, parent_gate); C_i = {c ∈ G : (c, i) ∈ E} denotes child gates feeding gate i, and G_int = {i ∈ G : C_i ≠ ∅}
- R: truth-table rows (data/truth_table.csv: row)

Parameters
- A_r ∈ {0, 1}: external signal A in truth-table row r (truth_table.csv: value_a)
- B_r ∈ {0, 1}: external signal B in truth-table row r (truth_table.csv: value_b)
- T_r ∈ {0, 1}: required circuit output in truth-table row r (truth_table.csv: target_output)

Variables
- NOR_i ∈ {0, 1}: 1 if candidate NOR gate i is included in the circuit, ∀ i ∈ G
- inputA_i ∈ {0, 1}: 1 if external input A is wired into gate i, ∀ i ∈ G
- inputB_i ∈ {0, 1}: 1 if external input B is wired into gate i, ∀ i ∈ G
- output_{i,r} ∈ {0, 1}: binary output signal of gate i in truth-table row r, ∀ i ∈ G, r ∈ R

Objective
- min Σ_{i∈G} NOR_i

Constraints
- Output gate selection & target truth table: NOR_{g_out} ≥ 1; output_{g_out,r} = T_r, ∀ r ∈ R
- External inputs require active gate: NOR_i ≥ inputA_i and NOR_i ≥ inputB_i, ∀ i ∈ G
- Two-input fan-in limit: Σ_{c∈C_i} NOR_c + inputA_i + inputB_i ≤ 2, ∀ i ∈ G_int
- Child gate 1 forces parent NOR output 0: output_{c,r} + output_{p,r} ≤ 1, ∀ (c, p) ∈ E, r ∈ R
- External input 1 forces NOR output 0: A_r · inputA_i + output_{i,r} ≤ 1 and B_r · inputB_i + output_{i,r} ≤ 1, ∀ i ∈ G, r ∈ R
- All-zero inputs force active NOR output 1: A_r · inputA_i + B_r · inputB_i + Σ_{c∈C_i} output_{c,r} + output_{i,r} − NOR_i ≥ 0, ∀ i ∈ G, r ∈ R
- Inactive gate outputs 0: NOR_i − output_{i,r} ≥ 0, ∀ i ∈ G, r ∈ R
