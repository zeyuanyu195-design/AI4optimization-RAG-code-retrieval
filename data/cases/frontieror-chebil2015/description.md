A planner selects items to pack into a single knapsack of fixed nonnegative integer capacity `b`. Items are partitioned into `N` disjoint classes (families), where class `i` contains `n_i` candidate items. Each item `(i, j)` has a nonnegative integer profit `c_ij` and a nonnegative integer weight `a_ij`.

Selecting any item from class `i` requires activating (setting up) class `i`. Activating class `i` consumes `d_i` units of knapsack capacity and adds a negative setup contribution `f_i < 0` to total profit (reducing net profit by `|f_i|`). The sum of weights of all selected items plus the setup capacity consumptions of all activated classes must not exceed `b`. Choose binary class activation decisions and binary item selection decisions to maximize net profit.

Available input files:
- `data/instance.json`: JSON object containing `N` (number of classes), `b` (knapsack capacity), and `classes` (list of `{class_id, n_i, f_i, d_i, items}`, where `f_i` is a negative integer setup profit term, `d_i` is class setup capacity consumption, and `items` is a list of `{item_id, a_ij, c_ij}`).
