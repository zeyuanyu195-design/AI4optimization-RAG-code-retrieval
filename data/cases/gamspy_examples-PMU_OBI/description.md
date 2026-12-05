An electric power transmission operator wants to maximize network observability across the buses of a transmission grid without zero-injection buses when only a limited number of Phasor Measurement Units (PMUs) can be deployed. Transmission lines connect pairs of buses bidirectionally. Installing a PMU at a bus provides direct voltage and incident current phasor measurements that can observe both the host bus itself and all directly connected neighboring buses.

Subject to an upper bound on the total number of installed PMUs, choose which buses receive a PMU and which buses are observed—where a bus can be marked observable only if a PMU is installed at that bus or at one or more of its directly adjacent neighboring buses—so as to maximize the total number of observable buses in the network.

Available input files:
- data/buses.csv — network buses. Columns: bus.
- data/branches.csv — undirected transmission lines connecting pairs of buses. Columns: from_bus, to_bus.
- data/parameters.csv — scalar budget parameter. Columns: parameter, value (max_pmus).
