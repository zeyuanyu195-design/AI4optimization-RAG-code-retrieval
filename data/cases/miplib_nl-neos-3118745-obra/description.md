A construction project manager must schedule and subcontract a large project decomposed into `N1` distinct sub-tasks (such as foundation, wiring, and plumbing work) across `N2` available subcontractors. Each task may be assigned to at most one subcontractor, and assigning a task to a subcontractor generates a task- and subcontractor-specific profit.

Two types of resource limits govern the assignments:
1. Global subcontractor capacity: Each subcontractor has a maximum global resource capacity across the entire project (for example, total workforce or equipment hours), and executing a given task consumes a specified amount of that subcontractor's global resource.
2. Local zone limits: The project is partitioned into `M` zones (or phases), each covering a contiguous range of task IDs from `Start_Task_ID` through `End_Task_ID`. Each zone has a strict cap on local resource consumption (such as on-site storage space or local power load), and assigning a task within that zone to a subcontractor consumes a specified amount of local resource.

The project's total benchmark potential value is given by scalar parameter `Y`. Unrealized profit (opportunity cost) is defined as `Y` minus the total profit earned from all assigned tasks, and is nonnegative. Assign each task to at most one subcontractor while respecting all subcontractor global capacities and zone local resource limits so as to minimize unrealized profit.

Available input files:
- `data/parameters.csv` — scalar parameters with columns `parameter, value` (`N1`, `N2`, `M`, `Y`).
- `data/C1.csv` — global subcontractor capacities with columns `Subcontractor_ID, Capacity`.
- `data/C2.csv` — task-subcontractor profit matrix with column `Task_ID` followed by subcontractor columns `1..N2`.
- `data/C3.csv` — task-subcontractor global resource consumption matrix with column `Task_ID` followed by subcontractor columns `1..N2`.
- `data/C4.csv` — task-subcontractor local zone resource consumption matrix with column `Task_ID` followed by subcontractor columns `1..N2`.
- `data/C5.csv` — zone definitions and local resource caps with columns `Zone_ID, Start_Task_ID, End_Task_ID, Local_Resource_Limit`.
