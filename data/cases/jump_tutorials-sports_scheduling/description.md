A sports conference needs a single round-robin season schedule for its teams: with an even number of teams, the season has one week fewer than the number of teams, and every pair of distinct teams must meet exactly once, with one of the two teams hosting the game. Each team plays at most one game per week and never plays itself. Every team must host roughly half of its games: the total number of home games of each team across the season must be at least half the number of weeks (rounded down) and at most one more than that. To protect players from long road trips, no team may play more than two away games in any window of three consecutive weeks.

To remove equivalent relabelings of the schedule, the first team in the team list has a fixed schedule: it plays the remaining teams in the order they appear in the list, one per week, hosting in odd-numbered weeks and playing away in even-numbered weeks.

Construct any valid home-and-away season schedule satisfying all of these rules (a pure feasibility problem with zero objective cost).

Available input files (paths relative to working directory):
- data/teams.csv — one row per team, in list order. Columns: team (short code), institution.
