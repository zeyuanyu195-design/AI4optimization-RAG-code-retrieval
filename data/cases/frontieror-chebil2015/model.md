Sets
- C = {class_id : cls in classes}: item classes (data/instance.json: classes[].class_id, size N).
- J_i = {item_id : item in cls.items}: items belonging to class i in C (classes[].items[].item_id, size n_i).

Parameters
- b >= 0: total knapsack capacity (data/instance.json: b).
- f_i < 0: negative setup profit term of class i in C (classes[].f_i).
- d_i >= 0: setup capacity consumption of class i in C (classes[].d_i).
- c_ij >= 0: profit of item j in J_i of class i in C (items[].c_ij).
- a_ij >= 0: weight (capacity consumption) of item j in J_i of class i in C (items[].a_ij).

Variables
- y_i in {0, 1}: 1 if class i is activated, 0 otherwise, for all i in C.
- x_ij in {0, 1}: 1 if item j of class i is packed in the knapsack, 0 otherwise, for all i in C, j in J_i.

Objective
- Maximize net item profit including negative class setup terms:
  max sum_{i in C} sum_{j in J_i} c_ij * x_ij + sum_{i in C} f_i * y_i

Constraints
- Knapsack capacity:
  sum_{i in C} sum_{j in J_i} a_ij * x_ij + sum_{i in C} d_i * y_i <= b
- Class activation linking:
  x_ij - y_i <= 0, for all i in C, j in J_i
