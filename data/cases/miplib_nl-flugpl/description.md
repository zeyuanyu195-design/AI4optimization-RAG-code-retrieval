A commercial airline plans monthly fleet composition, aircraft acquisitions, and crew overtime over a multi-period planning horizon to meet required flight hours at minimum total operating cost.

In the first period, the active standard fleet is fixed to the initial aircraft balance (modeled as a nonnegative continuous variable fixed by the period-1 balance equation). In every subsequent period, the standard fleet must be an integer within specified minimum and maximum fleet bounds, equal to the retained fraction of the previous period's standard fleet plus the integer number of new rental/acquired aircraft inducted in the previous period.

In each period, each active standard aircraft supplies standard flight hours, whereas each newly inducted aircraft consumes training and integration flight hours in the period it is acquired before joining the standard fleet in the next period. Additional flight hours can be supplied via continuous overtime, capped at 20 overtime hours per active standard aircraft in that period (the `max_overtime` column in `periods.csv` is unused). Net available flight hours in every period must meet or exceed the period's minimum flight-hour requirement. Each period's integer aircraft acquisitions cannot exceed the maximum acquisition limit. Minimize the sum over all periods of standard fleet operating costs, new aircraft acquisition costs, and overtime costs.

Available input files:
- data/periods.csv: period, aircraft_balance, min_flight_hours, max_overtime.
- data/parameters.csv (single-row wide table): standard_aircraft_cost, rental_aircraft_cost, overtime_cost, standard_aircraft_hours, rental_aircraft_hours, max_rental_aircraft, aircraft_retention_rate, min_standard_aircraft_period_2_6, max_standard_aircraft_period_2_6.
