A macroeconomic planner allocates sectoral investment, domestic savings, imports, consumption, and foreign capital inflows across an extended horizon TE consisting of a base year t_0 followed by planning years T = (t_1, …, t_nT). Production occurs in two sectors—non-traded and traded—characterized by sector-specific capital-output ratios.

In the base year t_0, capital stocks are fixed to zero in all sectors, consumption is fixed to base consumption, and sectoral investment is fixed to base total investment in the non-traded sector and zero in the traded sector. Across all extended periods, total investment equals the sum of nonnegative sectoral investments, capital stock in each sector accumulates the prior year's sectoral investment, total investment is nondecreasing and grows by at most the maximum investment growth rate per year, and consumption grows by at least the population growth rate per year.

In every planning year t_k ∈ T (1-based index k = 1, …, nT):
- Gross national product (GNP) equals total nonnegative net output across sectors, and also equals consumption plus total investment minus net foreign capital inflow.
- Total investment equals nonnegative gross savings plus net foreign capital inflow.
- Exports grow exponentially from base exports at the annual export growth rate; net foreign capital inflow equals traditional imports minus exports minus traded-sector output.
- Sector output cannot exceed base-year output (equal to base GNP for the non-traded sector and zero for the traded sector) plus capital stock divided by the sector's capital-output ratio.
- Gross savings cannot exceed base savings plus the marginal savings rate times GNP growth above base GNP.
- Traditional imports must be at least base imports plus marginal import propensities applied to GNP growth above base GNP and total investment growth above base total investment.
- Net foreign capital inflow cannot exceed the aid-to-GNP ratio times GNP, and in the final specified number of aid-free years (where nT − k is strictly below the aid-free year count) net capital inflow has an upper bound of zero (unbounded below).

Total discounted aid equals the sum of net foreign capital inflows discounted at the planning discount rate. Maximize social welfare: discounted planning-horizon consumption minus the foreign-capital cost weight times total discounted aid, plus a post-plan terminal weight times terminal-year GNP valued via the post-plan discount rate, post-plan growth rate, and marginal savings rate.

Available input files:
- data/periods.csv — ordered extended horizon years. Columns: period.
- data/sectors.csv — economic sectors. Columns: sector, is_traded, capital_output_ratio.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains sb, tib, mb, eb, gnpb, cb, rho, r, g, gama, d, alpha, mgnp, mi, p, beta, ee, q, num.
