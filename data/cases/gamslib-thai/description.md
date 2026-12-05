The navy must bring newly recruited personnel from several coastal ports to its training center. Each port has a known number of recruits waiting to be picked up. Transport is done by ships of several classes; each class has a passenger capacity (in men) and a limited number of ships available.

A fixed catalogue of candidate voyages is given. Each voyage leaves the training center, visits a specific set of one or more ports, and returns; its round-trip distance is known. Not every ship class can enter every port: a ship class may perform a voyage only if it is able to call at every port on that voyage.

Decide how many times each feasible (voyage, ship class) combination is sailed (a whole number) and how many recruits are picked up at each port on each sailed voyage, such that:
- all recruits waiting at every port are picked up;
- on each voyage/ship-class combination, the total number of men picked up over all ports of the voyage does not exceed the ship capacity times the number of times that combination is sailed;
- for each ship class, the total number of voyages assigned to that class does not exceed the number of ships of that class available.

The objective is a weighted sum of three terms, to be minimized: the total number of voyages sailed (first weight), the total distance sailed by the ships (second weight times voyage distance per sailing), and the total personnel-distance, i.e. men picked up on a voyage times the voyage distance (third weight).

Available input files (paths relative to working directory):
- data/ports.csv — one row per port. Columns: port, men_to_transport.
- data/ship_classes.csv — one row per ship class. Columns: ship_class, capacity_men, ships_available.
- data/port_ship_capability.csv — one row per (port, ship class) pair where the class can call at the port. Columns: port, ship_class.
- data/voyages.csv — one row per candidate voyage. Columns: voyage, distance.
- data/voyage_ports.csv — one row per port visited by a voyage. Columns: voyage, port.
- data/parameters.csv — scalar weights. Columns: parameter, value. Contains weight_ship_voyages, weight_ship_distance, weight_personnel_distance.
