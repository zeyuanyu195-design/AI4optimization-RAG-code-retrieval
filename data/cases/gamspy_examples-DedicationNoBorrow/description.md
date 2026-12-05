An institutional investor constructs a buy-and-hold fixed-income bond portfolio at the initial planning year to fund a known sequence of annual liabilities over a multi-year horizon without short-term borrowing. Each candidate bond has a quoted price per par unit, an annual coupon rate per par unit, and a calendar maturity year. Dividing quoted price and coupon by the face-value par unit gives the unit purchase price and unit annual coupon per monetary unit of face value, and subtracting the initial calendar year from the maturity year gives the bond's maturity offset in years.

At time index zero (the initial year), the investor supplies upfront cash and purchases nonnegative face-value amounts of the candidate bonds, with any unspent cash carried forward as reinvested surplus. In each subsequent year up to a bond's maturity offset, the bond pays its unit annual coupon, plus 1 unit of principal redemption in its exact maturity year (and if a bond matures at time zero, its redemption occurs at time zero without coupon). No borrowing is permitted in any period, and short selling of bonds is not allowed.

In every year of the horizon, cash inflows must match cash outflows:
- At time zero, upfront cash investment plus any time-zero bond redemptions equals the total purchase cost of bonds plus time-zero surplus reinvested.
- In every subsequent year (time index greater than zero), bond coupon and principal cashflows plus prior-year surplus grown by 1 plus the prior year's reinvestment rate must equal the scheduled annual liability plus current-year surplus reinvested (or terminal surplus at the end of the horizon).

Determine the nonnegative face value to purchase of each bond and the nonnegative cash surplus reinvested in each year so as to minimize the upfront cash investment required at time zero.

Available input files (paths relative to working directory):
- data/bonds.csv — candidate fixed-income bonds. Columns: bond, price, maturity, coupon.
- data/periods.csv — ordered annual planning years, scheduled liabilities, and annual reinvestment rates. Columns: year, liability, reinvestment_rate.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains now_year, face_value_par.
