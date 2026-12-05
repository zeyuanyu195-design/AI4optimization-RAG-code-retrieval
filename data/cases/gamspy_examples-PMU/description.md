An electric power transmission operator plans to install Phasor Measurement Units (PMUs) across the buses of a transmission network without zero-injection buses. Transmission lines connect pairs of buses bidirectionally. Installing a PMU at a bus provides direct voltage and current phasor measurements that make both the host bus itself and every directly connected neighboring bus observable.

Decide at which buses to install PMUs so that every bus in the network is observable—either by hosting a PMU directly or by being adjacent via a transmission line to at least one bus with a PMU—while minimizing the total number of installed PMUs.

Available input files:
- data/buses.csv — network buses. Columns: bus.
- data/branches.csv — undirected transmission lines connecting pairs of buses. Columns: from_bus, to_bus.
