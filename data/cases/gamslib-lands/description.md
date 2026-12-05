An electric utility plans first-stage capacity investments across several power plant types to serve next-period electricity demands across multiple operating modes under demand uncertainty.

First-stage installed capacities are chosen before the demand scenario is realized. Total installed capacity across all plant types must be at least a required minimum total capacity, and total first-stage investment expenditure cannot exceed an available investment budget.

Uncertainty is represented by a finite set of scenarios, each with a known probability. Operating modes flagged as uncertain take their scenario-specific demand in each scenario, while deterministic operating modes keep their fixed base demand across all scenarios. In each scenario, each plant can be dispatched across the operating modes: for every plant and scenario, the sum of its operating levels across all modes cannot exceed its installed capacity, and for every mode and scenario, total dispatch across all plants must meet or exceed that mode's demand in that scenario. Installed capacities and scenario operating levels are nonnegative continuous quantities.

Choose the installed capacity of each plant type and the scenario-dependent operating levels to minimize total expected cost, defined as first-stage capacity investment cost plus probability-weighted expected second-stage operating cost across all scenarios.

Available input files (paths relative to working directory):
- data/plants.csv — power plant types and unit capacity investment costs. Columns: plant, investment_cost.
- data/modes.csv — operating modes, uncertainty indicator (1 if scenario-dependent, 0 if fixed), and fixed base demand. Columns: mode, is_uncertain, base_demand.
- data/scenarios.csv — demand scenarios, scenario probabilities, and demand for uncertain modes. Columns: scenario, probability, uncertain_demand.
- data/operating_costs.csv — unit operating costs by plant type and operating mode. Columns: plant, mode, operating_cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains min_installed_capacity and budget_limit.
