An asset-liability manager constructs a fixed-income bond portfolio to immunize a multi-year stream of scheduled liabilities against parallel shifts in the term structure of interest rates while maximizing the portfolio's Fisher-Weil duration-weighted yield.

Time is measured in elapsed years starting from zero at the current planning year across an ordered sequence of annual periods, each associated with a scheduled liability payment and a continuously compounded spot interest rate. Each candidate bond has a maturity calendar year, an annual coupon rate quoted as a percentage of par (divided by 100 per unit of face value), a yield rate, and a reference quoted price (not used in spot-rate valuation). Per unit of face value, a bond pays its unit coupon in every positive year up to and including its maturity year, plus a unit principal redemption in its maturity year.

Using continuous-time discounting with each period's spot rate and elapsed time in years, compute the theoretical present value, Fisher-Weil duration, and convexity of one unit of face value of each bond, as well as the present value, Fisher-Weil duration, and convexity of the liability stream.

Choose nonnegative face-value holdings of the bonds so that:
1. Present-value matching: the total present value of the bond portfolio equals the present value of the liability stream.
2. Duration matching: the value-weighted Fisher-Weil duration of the bond portfolio equals the Fisher-Weil duration of the liability stream.
3. Convexity protection: the value-weighted convexity of the bond portfolio is at least the convexity of the liability stream.

Maximize the duration-and-present-value-weighted portfolio yield (normalized by the product of liability present value and liability duration).

Available input files:
- data/bonds.csv — candidate bonds. Columns: bond, price (quoted percentage of par, reference only), maturity_year, coupon (annual percentage of par), yield_rate.
- data/periods.csv — ordered annual horizon periods. Columns: year, liability, spot_rate (continuously compounded annual spot rate).
- data/parameters.csv — scalar parameters. Columns: parameter, value (current_year).
