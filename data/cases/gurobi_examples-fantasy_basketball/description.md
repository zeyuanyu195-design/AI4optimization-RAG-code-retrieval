A fantasy basketball participant must assemble an optimal lineup of professional basketball players from a single-day slate of scheduled games so as to maximize total predicted fantasy points. Candidate players on the target slate are listed in `target_games.csv` along with each player's designated court position `Pos` and contest `Salary`. Player performance forecasts are provided in `results_target_advanced.csv` under `PredictedFantasyPoints`; retain the players appearing in `target_games.csv` and match each player by exact `Player` name to `results_target_advanced.csv` to obtain their predicted fantasy points.

A valid lineup must select exactly one eligible player for each distinct court position `Pos` present in `target_games.csv`, and the combined `Salary` of all selected players may not exceed the total budget `salary_cap`. Each player on the slate may be either selected once or left off the roster.

Decide which players to select for the lineup to maximize the sum of predicted fantasy points across the chosen roster while respecting position-eligibility and salary-cap constraints.

Available input files (paths relative to working directory):
- data/target_games.csv — eligible players on the target game slate. Columns: Player, Pos, Team, Opp, Salary.
- data/results_target_advanced.csv — player fantasy-point forecasts. Columns: Player, MainPosition, AlternativePosition, Team, Opp, Salary, PredictedFantasyPoints, Points/Salary Ratio.
- data/parameters.csv — scalar parameters (parameter, value): salary_cap.
