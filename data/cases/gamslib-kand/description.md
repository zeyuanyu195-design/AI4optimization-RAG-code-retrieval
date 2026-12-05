A refinery purchases and stocks raw materials at present so that they can be refined to meet uncertain product demands across future time periods. Management must decide now how many units of each raw material to purchase and earmark for each future time period, subject to a single overall inventory capacity limit on the total quantity of raw materials purchased and stocked across all raw materials and periods combined.

Each unit of a raw material processed in a given period simultaneously yields fixed amounts of each finished product according to the refinery yield table. Future demand uncertainty is represented by a scenario tree whose nodes are partitioned across the future time periods. First-period nodes have unconditional probabilities equal to their given conditional probabilities, whereas each second-period node has an unconditional probability equal to its conditional probability multiplied by the conditional probability of its parent node in the scenario tree.

In every scenario node, demand for each product must be completely satisfied by the refined output from raw materials earmarked for that node's time period plus any outsourced product quantity purchased in that node at a period- and product-specific unit outsourcing cost. All purchase and outsourcing quantities are nonnegative continuous decisions. Minimize the sum of present raw-material purchase costs and expected future outsourcing costs across all scenario nodes.

Available input files (paths relative to working directory):
- data/raw_materials.csv — one row per raw material. Columns: raw_material, purchase_cost.
- data/products.csv — one row per finished product. Columns: product.
- data/periods.csv — ordered future time periods. Columns: period.
- data/yields.csv — refined product output per unit of raw material. Columns: product, raw_material, yield_rate.
- data/outsourcing_costs.csv — unit cost of outsourcing a product in a period. Columns: product, period, outsourcing_cost.
- data/nodes.csv — scenario tree nodes, their time period, and conditional branch probability. Columns: node, period, conditional_prob.
- data/scenario_tree.csv — directed parent-to-child links between scenario nodes across consecutive periods. Columns: parent_node, child_node.
- data/demands.csv — product demand at each scenario node. Columns: node, product, demand.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains inventory_capacity.
