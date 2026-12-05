A naval command must transport newly inducted recruits from several coastal ports to a central training base using a heterogeneous fleet of ships. Each port has a given number of recruits awaiting transport. Ships are grouped into classes, with each class characterized by its passenger capacity (in men per sailing), the number of ships available in the fleet, and the subset of ports it is physically capable of entering.

A set of candidate round-trip voyages from the training base is predefined. Each voyage visits a specified subset of ports and covers a known round-trip distance. A ship class is eligible to sail a candidate voyage if and only if that class is capable of entering every port visited on that voyage. Each available ship can perform at most one voyage, so the integer number of sailings assigned across all eligible voyages for a ship class cannot exceed the fleet count of that class. Recruits picked up at ports along a feasible voyage–class pairing are treated as continuous quantities whose sum across all ports on that voyage cannot exceed the class passenger capacity multiplied by the integer number of times that voyage–class pairing is sailed, and every port's total pickup must meet or exceed its recruit demand.

Three aggregate performance metrics are tracked: total voyages sailed, total ship-miles (round-trip voyage distance summed over sailings), and total man-miles (round-trip voyage distance multiplied by recruits transported across all ports and sailings). Minimize the weighted sum of total voyages, ship-miles, and man-miles using the given scenario weights.

Available input files (paths relative to working directory):
- data/ports.csv — coastal pickup ports. Columns: port, men_needing_transport.
- data/ship_classes.csv — fleet ship classes. Columns: ship_class, ship_capacity, ships_available.
- data/port_capability.csv — compatible (ship_class, port) pairs where the ship class can dock. Columns: ship_class, port.
- data/voyages.csv — candidate round-trip voyages. Columns: voyage, distance.
- data/voyage_ports.csv — ports visited on each candidate voyage. Columns: voyage, port.
- data/parameters.csv — scalar objective weights. Columns: parameter, value. Contains w1_voyage_weight, w2_ship_miles_weight, w3_man_miles_weight.
