Determine the real and imaginary components of a complex unknown vector that satisfies a square system of complex linear algebraic equations. Each equation in the system pairs complex-valued matrix coefficients (given by their real and imaginary parts) with complex-valued unknowns (decomposed into real and imaginary decision variables) to match a complex right-hand-side target vector.

Using complex multiplication rules, the product of a complex coefficient and a complex unknown contributes the difference of real-times-real and imaginary-times-imaginary products to the real balance of an equation, and the sum of imaginary-times-real and real-times-imaginary products to the imaginary balance. Because the problem is formulated as a pure feasibility linear program with a zero objective, any vector of unbounded continuous real and imaginary components satisfying both the real-part and imaginary-part linear equality equations for every row is optimal.

Available input files:
- data/rhs.csv — one row per complex equation (defining the index set of equations and unknowns). Columns: equation, real_rhs, imag_rhs.
- data/matrix.csv — one row per (equation, variable) entry of the complex coefficient matrix. Columns: equation, variable, real_coeff, imag_coeff.
