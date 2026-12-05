A fixed-income portfolio manager constructs a dedicated bond portfolio at the initial planning year to fund a known stream of annual liabilities over a multi-year horizon while maximizing terminal wealth (horizon return) at the end of the final year.

Each candidate bond is quoted by its clean price and annual coupon rate as percentages of par (divided by 100 per unit of face value) and has a known calendar maturity year. Let elapsed time in years be measured from zero at the current year up to the final horizon year. Per unit of face value purchased at time zero, a bond generates an ex-coupon cash inflow equal to its unit coupon rate in every positive year up to and including its maturity year, plus unit principal redemption in its maturity year. Fractional face-value purchases are allowed, and short selling is prohibited.

Cash flows must balance in every year of the horizon:
- In the initial year (elapsed time zero), the initial budget plus any time-zero bond cash inflows and any one-year borrowing equals the total purchase cost of the bond portfolio plus any one-year surplus cash reinvested.
- In each intermediate year after the initial year and before the final horizon year, bond coupon and principal inflows, plus matured one-year reinvestment from the previous year (earning the previous year's reinvestment rate), plus new one-year borrowing must equal that year's scheduled liability obligation, plus repayment of the previous year's one-year borrowing (charged at the previous year's reinvestment rate plus a fixed borrowing spread), plus new one-year surplus reinvestment.
- In the final horizon year, no new borrowing or reinvestment occurs; bond cash inflows plus matured reinvestment from the penultimate year must cover the final year's liability, repay any penultimate-year borrowing with interest and spread, and leave the net terminal horizon return (which is unconstrained in sign).

Determine the face value of each bond to purchase and the annual reinvestment and borrowing amounts to maximize the terminal horizon return.

Available input files:
- data/bonds.csv — candidate bonds. Columns: bond, price (quoted percentage of par), maturity_year, coupon (annual coupon percentage of par).
- data/periods.csv — ordered planning years. Columns: year, liability, reinvestment_rate.
- data/parameters.csv — scalar parameters. Columns: parameter, value (current_year, borrowing_spread, initial_budget).
