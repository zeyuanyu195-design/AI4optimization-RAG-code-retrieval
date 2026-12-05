An econometrician estimates a semiparametric work-trip mode-choice model across a sample of commuter households deciding between driving an automobile and taking an alternative mode for the daily commute. Each household has an observed binary mode choice outcome and measurements on a set of explanatory covariates (travel cost and time differentials, household vehicle ownership, and an intercept term).

First standardize the design matrix across the household sample: for each covariate whose sample standard deviation (using denominator sample size minus one) is strictly positive, subtract its sample mean and divide by its sample standard deviation; for any covariate with zero sample standard deviation, set its standardized value to unity for every household. To identify scale, any covariate flagged as unit-normalized has its coefficient fixed to `unit_beta`, while every other covariate's coefficient is bounded symmetrically within `[−delta, +delta]`.

For each household, compute the tight disjunctive upper bound `omega` as `unit_beta` times the absolute standardized value of unit-normalized covariates plus `delta` times the sum of absolute standardized values of the remaining covariates. A binary indicator records whether the linear index has the weak sign matching the household's observed choice: when the indicator is active, `(1 − 2·choice)` times the household's standardized linear score cannot exceed zero, and when inactive, it is relaxed by `omega`. Choose the covariate coefficients and binary indicators to maximize the total number of sign coincidences across all households.

Available input files (paths relative to working directory):
- data/covariates.csv — explanatory variables. Columns: covariate, description, is_normalized_unit (1 if fixed to unit_beta, 0 otherwise).
- data/responses.csv — binary work-trip mode choice per household. Columns: household, choice.
- data/features.csv — raw covariate values in long format. Columns: household, covariate, value.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains delta and unit_beta.
