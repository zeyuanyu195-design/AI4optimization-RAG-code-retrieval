A manufacturer plans single-item production across an ordered horizon of discrete time periods to meet known per-period customer demands while allowing both inventory carry-over and backlogged shortages. The system begins before the first period with a given initial inventory level.

In each period, producing any positive quantity requires paying a fixed setup cost and is capped at a maximum single-period production capacity; if no setup occurs in a period, production in that period must be zero. Net ending inventory in the first period equals initial inventory plus production minus first-period demand, and in each subsequent period equals the previous period's net ending inventory plus current production minus current demand. Net ending inventory in each period is decomposed as nonnegative on-hand surplus minus nonnegative backlogged shortage, incurring a per-unit holding cost on surplus and a per-unit shortage penalty on backlog. Minimize the total setup, inventory holding, and shortage cost across all periods.

Available input files (paths relative to working directory):
- data/periods.csv — ordered planning periods and period demands. Columns: period, demand.
- data/parameters.csv — scalar cost, inventory, and capacity parameters (initial_inventory, setup_cost, holding_cost, shortage_cost, max_production). Columns: parameter, value.
