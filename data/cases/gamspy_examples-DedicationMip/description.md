A fixed-income manager constructs a dedicated bond portfolio at the initial planning year to fund a deterministic stream of annual liabilities over a multi-year horizon under even-lot trading restrictions and fixed plus proportional transaction costs. Each candidate bond has a quoted clean price per par value, an annual coupon per par value, and a calendar maturity year. Dividing quoted price and coupon by the face-value par unit yields the unit price and unit annual coupon per monetary unit of face value, while subtracting the initial year from the maturity year gives the bond's maturity offset in years.

At time index zero (the initial year), purchasing face value of bonds requires paying their unit prices; in each subsequent year up to a bond's maturity offset, the bond pays its unit annual coupon, plus 1 unit of principal redemption in its exact maturity year (and zero if a bond were to mature at time zero, where only any maturity redemption applies). In every year, cash inflows and outflows must balance:
- At time zero, upfront cash invested plus any time-zero bond cashflows plus short-term borrowing equals bond purchase outlay plus cash surplus reinvested.
- In intermediate years (after time zero and before the final horizon year), bond cashflows plus matured surplus from the prior year with interest at the prior year's reinvestment rate plus new short-term borrowing equal the year's liability plus repayment of prior-year borrowing at the prior year's reinvestment rate plus the borrowing spread, plus new surplus reinvested.
- In the final horizon year, no new borrowing is permitted; bond cashflows plus matured prior surplus equal the final liability plus repayment of prior borrowing with interest and spread, plus terminal surplus.

Purchases of each bond must occur in integer multiples of the specified even-lot size. An upper bound on lots for each bond is given by the ceiling of total horizon liabilities divided by the bond's unit price and lot size, defining a corresponding face-value cap equal to lot size times that lot bound. Including any positive quantity of a bond requires activating its binary inclusion indicator and incurs a fixed transaction fee per traded bond issue plus a variable transaction cost per unit of face value purchased.

Determine the bond lot purchases, portfolio inclusion indicators, short-term borrowing, and surplus reinvestments that minimize total cost (upfront cash investment plus total fixed and variable transaction costs).

Available input files (paths relative to working directory):
- data/bonds.csv — candidate fixed-income bonds. Columns: bond, price, maturity, coupon.
- data/periods.csv — ordered annual planning years, scheduled liabilities, and short-term reinvestment rates. Columns: year, liability, reinvestment_rate.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains now_year, face_value_par, borrowing_spread, lot_size, fixed_cost, variable_cost.
