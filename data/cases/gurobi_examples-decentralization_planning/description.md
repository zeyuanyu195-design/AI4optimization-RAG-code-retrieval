A company plans to decentralize operations by relocating some of its departments out of its headquarters city into regional cities, or keeping them at headquarters. Locating a department in a candidate city yields an annual relocation benefit (in thousands of dollars) from lower operating expenses, housing, recruitment, and regional incentives. At the same time, pairs of interacting departments incur annual inter-department communication costs (in thousands of dollars) that depend jointly on the city chosen for the first department and the city chosen for the second department.

Each department must be assigned to exactly one candidate city, and no city (including the headquarters city) may host more than a specified maximum number of departments. Determine the city assignment for every department that maximizes net annual gross margin, defined as total annual relocation benefits minus total annual inter-department communication costs (in thousands of dollars).

Available input files (paths relative to working directory):
- data/relocation_benefits.csv — one row per (department, city) pair. Columns: department, city, benefit (thousand dollars/year).
- data/communication_costs.csv — one row per interacting (dept1, city1, dept2, city2) placement quadruple with positive communication cost. Columns: dept1, city1, dept2, city2, communication_cost (thousand dollars/year).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_departments_per_city.
