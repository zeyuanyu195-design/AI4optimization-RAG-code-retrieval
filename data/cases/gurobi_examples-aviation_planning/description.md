An airline must revise its single-day flight schedule and reroute its aircraft when weather reduces airport capacity. The baseline schedule lists all planned flights for the day with assigned aircraft, origin, destination, departure time, and arrival time. Each aircraft also has a required start-of-day airport and end-of-day airport so next-day operations remain unaffected. Passenger booking records give ticket price and passenger count per itinerary row; a flight's revenue is the sum of price times passengers over its rows (zero if absent).

First, rank all airports in the baseline schedule by total incident planned flight endpoints (departures plus arrivals across the full table, breaking ties by first appearance) and select the top n_airports busiest airports. Retain only planned flights whose origin and destination are both selected, and consider only aircraft operating at least one retained flight.

For each retained aircraft, augment its retained flights with a start-of-day source node (start and end time 00:00) and an end-of-day sink node (start and end time 23:59); both boundary nodes have origin set to the aircraft's required ending airport and destination set to its required starting airport. Between any two distinct nodes of an aircraft, a directed transition is feasible if the first ends strictly before the second starts and the first's destination equals the second's origin; also include the direct source-to-sink idle transition so an aircraft may stay unused even when its start and end airports differ.

Each aircraft must traverse a path with one transition leaving its source, one entering its sink, and equal incoming and outgoing transitions at every retained flight. Each node in an aircraft's node set has a binary selection variable that may equal one only if an outgoing transition from that node is traversed. At each selected airport, total selected nodes across all retained aircraft having that airport as origin (including boundary nodes) may not exceed fraction alpha of all nodes in the aircraft node sets with that origin, and similarly for nodes having that airport as destination.

Choose operated flights and aircraft transitions to minimize total revenue lost from cancelled flights.

Available input files (paths relative to working directory):
- data/flight_rotations_2006-07-01.csv — baseline flights. Columns: flight, date, aircraft, ori, des, start_time (HH:MM), end_time (HH:MM), duration (HH:MM).
- data/starting_positions.csv — start-of-day positions. Columns: aircraft, airport.
- data/ending_positions.csv — end-of-day positions. Columns: aircraft, airport.
- data/flight_iterinaries.csv — passenger bookings. Columns: cost, n_pass, flight.
- data/parameters.csv — scalar parameters (parameter, value): n_airports, alpha.
