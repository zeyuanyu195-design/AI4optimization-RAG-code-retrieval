An international bond portfolio manager allocates unit capital across domestic (USD) and foreign (DEM and CHF) bonds over equally likely return scenarios, choosing both unhedged and currency-hedged portfolio weights to minimize mean absolute deviation around expected portfolio return while achieving at least a target expected return.

Each bond is denominated in one currency and has a known initial local-currency price and scenario-specific final local-currency prices, defining its local bond return in each scenario as final price minus initial price divided by initial price. Each currency has an initial USD exchange rate and scenario-specific final USD exchange rates, defining each currency's exchange-rate return as final rate minus initial rate divided by initial rate. Every scenario has uniform probability equal to the reciprocal of the scenario count.

For a USD-denominated bond, its unhedged USD return in a scenario equals its local bond return, whereas its hedged return coefficient is zero (as domestic bonds have no foreign-currency forward contract, so any hedged weight allocated to a domestic bond earns zero return). For a DEM- or CHF-denominated bond, its unhedged USD return equals its local bond return plus that currency's scenario exchange-rate return, while its hedged USD return equals its local bond return plus the corresponding USD-DEM or USD-CHF forward rate.

Nonnegative unhedged and hedged weights across all bonds must sum to one, and the probability-weighted expected portfolio return across scenarios must be at least the target expected return. In each scenario, a nonnegative absolute deviation variable must be at least both the positive and negative deviations of realized scenario portfolio return from expected portfolio return. Minimize the probability-weighted expected absolute deviation.

Available input files:
- data/bonds.csv — bonds, denomination currencies, and initial prices. Columns: bond, currency, initial_price.
- data/currencies.csv — currencies and initial USD exchange rates. Columns: currency, initial_exchange_rate.
- data/scenarios.csv — equally likely future scenarios. Columns: scenario.
- data/bond_prices.csv — final local-currency bond prices by scenario. Columns: scenario, bond, final_price.
- data/exchange_rates.csv — final USD exchange rates by scenario and currency. Columns: scenario, currency, final_exchange_rate.
- data/parameters.csv — scalar parameters. Columns: parameter, value (usd_dem_forward_rate, usd_chf_forward_rate, target_return).
