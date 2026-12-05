A multisector, multiskill economy plans sector output, capacity investment, agricultural capital, training, trade, and borrowing over fixed-interval periods (base, active, post-terminal) to maximize first active consumption.

Benchmark `tm60` flows are normalized and row-scaled to match base `gvp` and `exp` in `t68`, giving row rates (or overrides) projecting input-output, demand shares, and capital ratios `b0`. Output is capped by base output plus prior investments, covering intermediate use, investment, agricultural capital, geometric consumption growth, bounded tourism/exports, high-cost exports, margins, and upgrading inputs, plus terminal rows. Nonnegative net labor demand (minus unskilled labor freed by agricultural capital) is met by supply, downgrading, upgrading, and lagged training; net imports minus tourism match foreign inflows and investment minus savings under an `mps` bound.

Available input files:
- data/periods.csv (period, pfc, infc, fdp_up); data/origins.csv (origin, grp, rho_ovr, csm, es, glo, gup); data/accounts.csv (table, row, col, val).
- data/employment.csv (sector, skill, emp68, prod_pct, ssr); data/workforce.csv (period, skill, supply, flags); data/training.csv (kind, s_out, lag, s_act, val); data/parameters.csv (parameter, value).
