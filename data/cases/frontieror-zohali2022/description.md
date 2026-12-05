A factory operates an assembly line with a fixed number of ordered workstations processing identical products in repeated cycles. Each task has a known execution time and must be assigned to exactly one station, with every station receiving at least one task. Precedence relations require any predecessor task to be assigned to an earlier or the same station as its successor, and to precede its successor within the station sequence whenever both share a station.

Within each station, assigned tasks execute in a linear sequence every cycle. Switching from one task to the immediately following task within the same cycle incurs an asymmetric forward setup time (satisfying the triangle inequality), whereas returning from the station's last task of a cycle to its first task of the next cycle incurs an asymmetric backward setup time (including a self-setup when a station has a single task). A station's total cycle load equals the sum of its assigned task processing times, consecutive forward setup times, and the closing backward setup time.

Determine the task-to-station assignments, global task ranks, and within-station task sequences to minimize the line cycle time (the maximum cycle load across all stations).

Available input files:
- `data/instance.json`: JSON object containing `num_tasks`, `num_stations`, optional reference `cycle_time`, `processing_times` (list of length `num_tasks`), `precedence_relations` (list of 1-indexed `[i, j]` pairs), `forward_setup_times` (`num_tasks x num_tasks` matrix), and `backward_setup_times` (`num_tasks x num_tasks` matrix).
