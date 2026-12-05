A digital logic designer wishes to synthesize a two-input, single-output combinational circuit using the minimum number of two-input NOR gates so that the circuit reproduces a prescribed Boolean truth table on external binary inputs A and B. A NOR gate outputs 1 if and only if all of its active input signals equal 0, and outputs 0 whenever at least one of its active input signals equals 1.

The optimal circuit is chosen as a subnetwork of a given tree-structured maximal network of candidate NOR gates. One designated root gate serves as the circuit's overall output gate (which must be selected and whose output in every truth-table row must match that row's target output). Each candidate gate has at most two inputs, with no fan-in merging or fan-out splitting: if selected, a gate may receive external input A, external input B, and/or the outputs of any selected child gates wired into it in the maximal network, provided the total number of active external inputs and selected child gates feeding into that gate does not exceed 2. An unselected gate cannot receive external inputs and must output 0 for all truth-table rows.

Select which candidate NOR gates to include, which external inputs (A and/or B) to connect to each gate, and the resulting gate output signals across all truth-table rows so as to minimize the total number of selected NOR gates.

Available input files (paths relative to working directory):
- data/gates.csv — candidate NOR gates in the maximal network. Columns: gate, is_output_gate (1 for the circuit output gate, 0 otherwise).
- data/gate_arcs.csv — directed wiring edges in the maximal network from child gate output to parent gate input. Columns: child_gate, parent_gate.
- data/truth_table.csv — truth-table rows specifying external binary input signals and required circuit output. Columns: row, value_a, value_b, target_output.
