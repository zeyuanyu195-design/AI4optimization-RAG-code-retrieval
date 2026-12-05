A manufacturing planner schedules multi-stage production and inventory across an acyclic multi-item bill-of-materials (BOM) network over a finite planning horizon of discrete periods. Items share capacitated production resources in every period.

Direct BOM links specify how many units of immediate child component i are consumed to assemble one unit of parent item j. Across all directed paths in the BOM network, let rho_{i,j} denote the total transitive number of units of item i embedded in one unit of downstream item j:
  rho_{i,j} = phi_{i,j} + sum_{r : (i,r) in BOM} phi_{i,r} * rho_{r,j}.
Using an echelon-stock formulation, echelon inventory E_{t,p} represents total stock of item p at the end of period t (both on-hand as item p and embedded inside all downstream items). Echelon inventory starts at zero at period 0. In each active period t, prior echelon inventory E_{t-1,p} plus current production x_{t,p} must equal ending echelon inventory E_{t,p} plus total echelon external demand D_{t,p} = d_{t,p} + sum_{q} rho_{p,q} * d_{t,q}. To ensure nonnegative physical inventory at every BOM stage, ending echelon stock E_{t,p} must be at least sum_{q : (p,q) in BOM} phi_{p,q} * E_{t,q}.

Producing any positive quantity x_{t,p} in period t requires activating binary setup indicator y_{t,p} and cannot exceed the period-item production upper bound UB_{t,p}. In each period t and for each shared resource k, total variable production resource consumption plus setup times across all items cannot exceed resource capacity M_{t,k}. Each item p incurs setup cost f_{t,p}, unit production cost c_{t,p}, and incremental echelon holding cost H_{t,p} = h_{t,p} - sum_{q : (q,p) in BOM} phi_{q,p} * h_{t,q} per unit of ending echelon stock E_{t,p}. Minimize total setup, production, and echelon inventory holding costs over the horizon.

Available input files:
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains num_periods.
- data/item_periods.csv — per-period item cost, demand, setup time, and production bound data. Columns: period, item, setup_cost, setup_time, variable_cost, demand, holding_cost, prod_ub.
- data/resource_usage.csv — variable resource consumption per unit produced. Columns: period, resource, item, usage.
- data/resource_capacities.csv — available capacity per period and resource. Columns: period, resource, capacity.
- data/bom.csv — direct bill-of-materials component requirements (child_item required per unit of parent_item). Columns: child_item, parent_item, quantity.
