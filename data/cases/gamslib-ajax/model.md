Sets
- M: mill machines (data/machines.csv: machine)
- G: paper grades (data/grades.csv: grade)

Parameters
- avail_m: available operating time on machine m in hours per month (machines.csv: available_hours), ∀ m ∈ M
- dem_g: monthly demand for paper grade g in tons (grades.csv: demand), ∀ g ∈ G
- price_g: selling price of paper grade g in dollars per ton (grades.csv: price), ∀ g ∈ G
- prate_{g,m}: production rate of grade g on machine m in tons per hour (production_specs.csv: production_rate), ∀ g ∈ G, m ∈ M
- pcost_{g,m}: production cost of grade g on machine m in dollars per ton (production_specs.csv: production_cost), ∀ g ∈ G, m ∈ M

Variables
- outp_{g,m} ≥ 0, continuous: monthly output of paper grade g on machine m in tons, ∀ g ∈ G, m ∈ M

Objective
- max Σ_{g∈G} dem_g · price_g − Σ_{g∈G} Σ_{m∈M} pcost_{g,m} · outp_{g,m}

Constraints
- Machine capacity: Σ_{g∈G} (1 / prate_{g,m}) · outp_{g,m} ≤ avail_m, ∀ m ∈ M
- Grade demand: Σ_{m∈M} outp_{g,m} = dem_g, ∀ g ∈ G
