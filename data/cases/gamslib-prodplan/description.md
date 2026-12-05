A manufacturer plans single-item lot-sizing production across a finite sequence of discrete time periods to satisfy known period demands without backlogging. An initial inventory stock is available at the start of the first period (no larger than first-period demand), and in every period the available supply from prior-period ending stock (or initial stock in the first period) plus current production must equal current-period demand plus current-period ending stock.

Producing any positive quantity in a period requires setting up the machine in that period, incurring a fixed setup cost in addition to a per-unit production cost. When the machine is set up in period t, production in period t cannot exceed a period-specific upper bound calculated by summing, over every period k from t through the end of the horizon, the demand of period k minus the initial stock if t is the first period (and simply summing the demands of periods k from t through the end of the horizon for all subsequent periods t). End-of-period inventory incurs the full per-unit holding cost in every period prior to the last period, and half the per-unit holding cost in the final period. Production and inventory quantities are nonnegative continuous decisions, while machine setup decisions are binary.

Determine the setup, production, and inventory schedule that minimizes total setup, production, and inventory holding cost over the planning horizon.

Available input files (paths relative to working directory):
- data/periods.csv — ordered planning periods and their demands. Columns: period, demand.
- data/parameters.csv — scalar cost and inventory parameters. Columns: parameter, value. Contains setup_cost, production_cost, holding_cost, initial_stock.
