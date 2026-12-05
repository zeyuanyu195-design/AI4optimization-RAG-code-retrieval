An electric power transmission operator plans to install Phasor Measurement Units (PMUs) across the buses of a transmission network without zero-injection buses. Transmission lines connect pairs of buses bidirectionally. Installing a PMU at a bus provides voltage and incident current phasor measurements that make both the host bus itself and every directly connected neighboring bus observable.

The installation cost of a PMU depends on the number of measurement channels required at its host bus: placing a PMU at a bus incurs a fixed base unit cost plus an incremental channel cost for every transmission line connected to that bus. Decide at which buses to install PMUs so that every bus in the network is observable at minimum total installation cost.

Available input files:
- data/buses.csv — network buses. Columns: bus.
- data/branches.csv — undirected transmission lines connecting pairs of buses. Columns: from_bus, to_bus.
- data/parameters.csv — scalar cost parameters. Columns: parameter, value (base_pmu_cost, channel_cost_per_line).
