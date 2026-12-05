A paper manufacturer produces several grades of paper across multiple mill machines over a monthly planning horizon. Each machine has a limited number of operating hours available during the month, and each paper grade has a fixed monthly demand (in tons) and a fixed selling price (in dollars per ton). Every grade can be manufactured on any machine at a machine- and grade-specific production rate (in tons per hour) and unit production cost (in dollars per ton). Production quantities may be fractional.

Determine how many tons of each paper grade to produce on each machine so that the exact monthly demand of every grade is satisfied without exceeding the available monthly operating hours on any machine, maximizing total monthly profit (monthly sales revenue from fulfilling all grade demands minus total production cost, in dollars).

Available input files (paths relative to working directory):
- data/machines.csv — one row per mill machine. Columns: machine, available_hours (hours per month).
- data/grades.csv — one row per paper grade. Columns: grade, demand (tons per month), price (dollars per ton).
- data/production_specs.csv — one row per (grade, machine) pair. Columns: grade, machine, production_rate (tons per hour), production_cost (dollars per ton).
