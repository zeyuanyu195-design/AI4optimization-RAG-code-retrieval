An institutional investor allocates capital across a set of municipal, corporate, and government bonds subject to credit-rating, maturity, and category diversification limits.

Each candidate bond has a numerical credit-rating score (where smaller numbers represent stronger credit quality), a time to maturity (in years), an annual pre-tax percentage yield, a marginal tax rate on interest income, and a binary indicator denoting whether the bond belongs to the designated corporate-and-government bond group. Total capital invested across all bonds equals the sum of individual nonnegative bond allocations and may not exceed max_total_investment. Combined investment in bonds belonging to the designated group (in_group = 1) must be at least min_group_investment. In addition, the investment-weighted average credit-rating score across the portfolio cannot exceed max_avg_rating (equivalently, total rating-weighted investment cannot exceed max_avg_rating times total investment), and the investment-weighted average maturity cannot exceed max_avg_maturity (total maturity-weighted investment cannot exceed max_avg_maturity times total investment).

Determine the nonnegative investment in each bond and total invested capital to maximize total annual after-tax return, where each unit invested in a bond earns (yield_pct / 100) * (1 - tax_rate).

Available input files (paths relative to working directory):
- data/bonds.csv — candidate bonds and attributes. Columns: bond, in_group (1 if in the designated group, 0 otherwise), rating, maturity, yield_pct, tax_rate.
- data/parameters.csv — scalar portfolio policy limits. Columns: parameter, value. Contains min_group_investment, max_avg_rating, max_avg_maturity, max_total_investment.
