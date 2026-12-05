A planner determines continuous operating levels for a set of bounded decision components to find the minimum attainable boundary value of a linear performance metric subject to linear inequality and equality restrictions. Each decision component must stay within its individual lower and upper operating bounds and contributes linearly to the performance objective according to its objective weight.

Across the system, weighted combinations of the decision components must satisfy upper-bound capacity inequalities as well as exact total-balance equations specified by the constraint sense and right-hand-side limit of each restriction. Determine continuous component levels within their bounds that satisfy every upper-bound and equality restriction while minimizing the total weighted objective value.

Available input files:
- data/variables.csv — decision components, bounds, and objective weights: variable, lower_bound, upper_bound, obj_coeff.
- data/constraints.csv — linear restrictions, senses, and right-hand sides: constraint, sense, rhs.
- data/coefficients.csv — nonzero linear constraint matrix entries: constraint, variable, coefficient.
