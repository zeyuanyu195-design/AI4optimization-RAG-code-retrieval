A railway operator runs an intercity line through several stations with a fixed daily timetable. Each train in the timetable consists of one or more consecutive trip legs; each leg departs a station at a given minute and arrives at the next station at a given minute, and has a forecast demand for first-class and for second-class seats. Trains are formed from self-propelled train units of a few types; each type offers a number of first-class seats and second-class seats, has a number of cars, and has a daily cost per unit owned.

Model the day as a circulation network. Its nodes are the station events (a station at a minute when some leg departs or arrives). Arcs are: (i) the service legs of the timetable; (ii) waiting arcs at each station from each event to the next later event at the same station; and (iii) one overnight arc per station from its last event of the day back to its first event, closing the daily cycle. For each unit type, the number of units on each arc is a nonnegative integer, and at every station event the number of units of each type arriving must equal the number departing. Units of each type flowing on the overnight arcs are the units the operator needs to own.

On every service leg, the units assigned must together supply at least the first-class demand and at least the second-class demand, and the total number of cars may not exceed the maximum train length allowed. If two trains used exactly the same leg (same stations and minutes), their demands would be added.

Decide the number of units of each type on every arc to minimize the total daily cost of the units needed overnight.

Available input files (paths relative to working directory):
- data/trips.csv — one row per timetable leg. Columns: train, from_station, departure (hhmm), to_station, arrival (hhmm), first_class_demand, second_class_demand (passengers).
- data/train_unit_types.csv — one row per unit type. Columns: unit_type, first_class_seats, second_class_seats, cars, cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_cars_per_trip.
